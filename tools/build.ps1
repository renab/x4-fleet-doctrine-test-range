param([Parameter(Mandatory)][string]$Libraries)
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot)
function Test-GameXml([xml]$Document,[string]$SchemaName) {
    $schemas=[System.Xml.Schema.XmlSchemaSet]::new()
    $schemas.XmlResolver=[System.Xml.XmlUrlResolver]::new()
    [void]$schemas.Add($null,(Resolve-Path (Join-Path $Libraries $SchemaName)).Path)
    $schemas.Compile()
    $Document.Schemas=$schemas
    $Document.Validate($null)
}
$root='fleet_doctrine_range'
[xml]$start=Get-Content "$root/libraries/gamestarts.xml" -Raw
[xml]$fragment='<gamestarts>'+$start.diff.add.InnerXml+'</gamestarts>'
Test-GameXml $fragment gamestarts.xsd
Test-GameXml ([xml](Get-Content "$root/md/JFR_Range.xml" -Raw)) md.xsd
Get-ChildItem $root -Recurse -File | ForEach-Object { [void]([xml](Get-Content $_.FullName -Raw)) }
Compress-Archive -Path $root -DestinationPath Fleet-Doctrine-Test-Range-0.10.zip -Force
$z=[IO.Compression.ZipFile]::OpenRead((Resolve-Path Fleet-Doctrine-Test-Range-0.10.zip))
try {if ($z.Entries.Count -ne 4) {throw 'Archive size'}; $z.Entries.FullName} finally {$z.Dispose()}
