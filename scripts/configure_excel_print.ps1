param(
  [Parameter(Mandatory=$true)][string]$WorkbookPath,
  [Parameter(Mandatory=$true)][string]$ExecutivePdfPath
)

$ErrorActionPreference = 'Stop'
$excel = $null
$book = $null
try {
  $excel = New-Object -ComObject Excel.Application
  $excel.Visible = $false
  $excel.DisplayAlerts = $false
  $book = $excel.Workbooks.Open((Resolve-Path $WorkbookPath).Path, $null, $false)

  $areas = @{
    'Executive Dashboard' = '$B$2:$M$35'
    'Customer Analysis' = '$B$2:$L$45'
    'Account Analysis' = '$B$2:$L$36'
    'Transaction Analysis' = '$B$2:$L$89'
    'Card Analysis' = '$B$2:$L$70'
    'Loan Analysis' = '$B$2:$L$36'
    'Subscription Analysis' = '$B$2:$L$58'
    'KPI Definitions' = '$B$2:$G$43'
  }

  foreach ($sheet in $book.Worksheets) {
    $setup = $sheet.PageSetup
    $setup.Orientation = 2       # xlLandscape
    $setup.PaperSize = 9         # xlPaperA4
    $setup.LeftMargin = 18
    $setup.RightMargin = 18
    $setup.TopMargin = 24
    $setup.BottomMargin = 24
    $setup.HeaderMargin = 10
    $setup.FooterMargin = 10
    $setup.CenterHorizontally = $true
    $setup.Zoom = $false
    $setup.FitToPagesWide = 1
    if ($sheet.Name -eq 'Executive Dashboard') { $setup.FitToPagesTall = 1 } else { $setup.FitToPagesTall = $false }
    $setup.PrintArea = $areas[$sheet.Name]
  }

  $execSheet = $book.Worksheets.Item('Executive Dashboard')
  $execSheet.Select()
  $book.Save()
  $pdfPath = [System.IO.Path]::GetFullPath($ExecutivePdfPath)
  $execSheet.ExportAsFixedFormat(0, $pdfPath, 0, $true, $false)
}
finally {
  if ($book) { $book.Close($true) }
  if ($excel) { $excel.Quit() }
  foreach ($obj in @($book, $excel)) {
    if ($obj) { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($obj) }
  }
  [GC]::Collect()
  [GC]::WaitForPendingFinalizers()
}
