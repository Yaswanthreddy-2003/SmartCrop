#!/usr/bin/env python3
"""
Minimal .po -> .mo compiler to use when msgfmt is not available.

Usage: python tools/compile_po.py path/to/django.po path/to/django.mo

This is intentionally small and only supports simple msgid/msgstr pairs
as produced by Django's makemessages output (no contexts, no plurals).
"""
import sys
import os
import struct


def parse_po(po_path):
    entries = {}
    with open(po_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    msgid = None
    msgstr = None
    collecting = None
    buffer = []

    def finish():
        nonlocal msgid, msgstr, buffer
        if msgid is not None:
            entries[msgid] = msgstr if msgstr is not None else ''
        msgid = None
        msgstr = None
        buffer = []

    for raw in lines:
        line = raw.strip('\n')
        if line.startswith('#') or line.strip() == '':
            # separator
            if line.strip() == '' and msgid is not None:
                finish()
            continue
        if line.startswith('msgid '):
            if msgid is not None:
                finish()
            collecting = 'id'
            msgid = line[len('msgid '):].strip().strip('"')
            # allow empty msgid (header) so we preserve metadata
            continue
        if line.startswith('msgstr '):
            collecting = 'str'
            msgstr = line[len('msgstr '):].strip().strip('"')
            continue
        # continuation lines
        if line.startswith('"') and line.endswith('"'):
            text = line.strip('"')
            if collecting == 'id' and msgid is not None:
                msgid += text
            elif collecting == 'str' and msgstr is not None:
                msgstr += text

    if msgid is not None:
        finish()

    return entries


def write_mo(catalog, mo_path):
    # Based on GNU gettext .mo format
    keys = sorted(catalog.keys())
    offsets = []
    ids = b""
    strs = b""
    for k in keys:
        idb = k.encode('utf-8')
        strb = catalog[k].encode('utf-8')
        offsets.append((len(ids), len(idb), len(strs), len(strb)))
        ids += idb + b'\0'
        strs += strb + b'\0'
    n = len(keys)
    # offsets
    header_size = 7 * 4
    orig_table_offset = header_size
    trans_table_offset = orig_table_offset + n * 8
    keystart = trans_table_offset + n * 8
    valuestart = keystart + len(ids)

    with open(mo_path, 'wb') as f:
        # header: magic, version, n, orig_table_offset, trans_table_offset, hash_size, hash_offset
        f.write(struct.pack('<IIIIIII', 0x950412de, 0, n, orig_table_offset, trans_table_offset, 0, 0))
        # original table (length, offset)
        for off_id, len_id, off_str, len_str in offsets:
            f.write(struct.pack('<II', len_id, keystart + off_id))
        # translation table (length, offset)
        for off_id, len_id, off_str, len_str in offsets:
            f.write(struct.pack('<II', len_str, valuestart + off_str))
        # write ids then strings
        f.write(ids)
        f.write(strs)


def main():
    if len(sys.argv) != 3:
        print('Usage: compile_po.py path/to/django.po path/to/django.mo')
        sys.exit(2)
    po = sys.argv[1]
    mo = sys.argv[2]
    if not os.path.exists(po):
        print('po file not found:', po)
        sys.exit(1)
    catalog = parse_po(po)
    # Ensure header exists and specifies UTF-8 charset so gettext uses correct decoding
    header = catalog.get('', '')
    if 'charset' not in header.lower():
        # Prepend a Content-Type header line indicating UTF-8
        header = 'Content-Type: text/plain; charset=UTF-8\n' + header
        catalog[''] = header
    write_mo(catalog, mo)
    print('Wrote', mo)


if __name__ == '__main__':
    main()
