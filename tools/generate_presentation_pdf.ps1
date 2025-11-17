# PowerShell helper to convert the presentation Markdown to PDF
# Usage:
# 1) Open PowerShell in the project root
# 2) Run: & .\tools\generate_presentation_pdf.ps1
# This script tries to use Pandoc if available. If Pandoc is not installed,
# it will open the Markdown in the default browser (after converting to HTML)
# and instruct you to print to PDF.

$md = "docs/presentation_script.md"
$pdf = "docs/presentation_script.pdf"
$html = "docs/presentation_script.html"

Function Use-Pandoc {
    $p = Get-Command pandoc -ErrorAction SilentlyContinue
    return $null -ne $p
}

if (Use-Pandoc) {
    Write-Host "Pandoc found. Converting Markdown to PDF..."
    # Try to use xelatex as default PDF engine for better fonts; if not present Pandoc will try default engine
    $args = @('-s', $md, '-o', $pdf, '--pdf-engine=xelatex')
    $proc = Start-Process -FilePath pandoc -ArgumentList $args -NoNewWindow -Wait -PassThru
    if ($proc.ExitCode -eq 0) {
        Write-Host "PDF generated: $pdf"
    } else {
        Write-Host "Pandoc exited with code $($proc.ExitCode). Try installing LaTeX or use the HTML fallback."
    }
} else {
    Write-Host "Pandoc not found. Creating HTML fallback and opening in default browser."
    # Convert markdown to simple HTML using basic replacements (minimal). If you have Pandoc, prefer that.
    try {
        $mdText = Get-Content $md -Raw -ErrorAction Stop
        $htmlText = "<html><head><meta charset='utf-8'><title>Presentation Script</title><style>body{font-family:Segoe UI, Arial, sans-serif;line-height:1.5;padding:24px;max-width:900px;margin:auto;color:#111}pre{background:#f4f4f4;padding:12px;border-radius:6px}</style></head><body>"
        # Very small Markdown -> HTML transforms (headers and code blocks). For more robust conversion install Pandoc.
        $lines = $mdText -split "\r?\n"
        foreach ($line in $lines) {
            if ($line -match '^#\s') { $htmlText += "<h1>" + ($line -replace '^#\s','') + "</h1>`n"; continue }
            elseif ($line -match '^##\s') { $htmlText += "<h2>" + ($line -replace '^##\s','') + "</h2>`n"; continue }
            elseif ($line -match '^###\s') { $htmlText += "<h3>" + ($line -replace '^###\s','') + "</h3>`n"; continue }
            elseif ($line -match '^```') { $htmlText += "<pre>"; continue }
            elseif ($line -eq '```') { $htmlText += "</pre>`n"; continue }
            else { $htmlText += "<p>" + [System.Web.HttpUtility]::HtmlEncode($line) + "</p>`n" }
        }
        $htmlText += "</body></html>"
        Set-Content -Path $html -Value $htmlText -Encoding UTF8
        Write-Host "HTML saved to $html. Opening in browser — print to PDF from the browser (File → Print)."
        Start-Process $html
        Write-Host "After printing, move the saved PDF to $pdf if you want that filename."
    } catch {
        Write-Host "Failed to make HTML fallback: $_"
    }
}
