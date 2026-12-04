$word = New-Object -ComObject Word.Application
$word.Visible = $false
$doc = $word.Documents.Add()

# Margins (72 points = 1 inch)
$doc.PageSetup.TopMargin = 72
$doc.PageSetup.BottomMargin = 72
$doc.PageSetup.LeftMargin = 72
$doc.PageSetup.RightMargin = 72

$selection = $word.Selection

# National Header
$selection.ParagraphFormat.Alignment = 1 # Center
$selection.Font.Name = "Arial"
$selection.Font.Size = 11
$selection.Font.Bold = $true
$selection.TypeText("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM")
$selection.TypeParagraph()
$selection.TypeText("Độc lập - Tự do - Hạnh phúc")
$selection.TypeParagraph()
$selection.Font.Bold = $false
$selection.TypeText("-------------------")
$selection.TypeParagraph()
$selection.TypeParagraph()

# Title Style
$selection.ParagraphFormat.Alignment = 1 # Center
$selection.ParagraphFormat.SpaceAfter = 12
$selection.Font.Name = "Arial"
$selection.Font.Size = 16
$selection.Font.Bold = $true
$selection.Font.Color = 8388608 # Dark Blue
$selection.TypeText("GIẤY ĐỀ NGHỊ THANH TOÁN")
$selection.TypeParagraph()

# Reset Selection Format for body text
$selection.ParagraphFormat.Alignment = 0 # Left
$selection.ParagraphFormat.SpaceAfter = 6
$selection.Font.Size = 11
$selection.Font.Bold = $false
$selection.Font.Color = 0 # Black

# Meta Info
$selection.Font.Bold = $true
$selection.TypeText("Kính gửi: ")
$selection.Font.Bold = $false
$selection.TypeText("Ban Giám đốc Công ty, Phòng Kế toán - Tài chính")
$selection.TypeParagraph()

$selection.Font.Bold = $true
$selection.TypeText("Bộ phận đề nghị: ")
$selection.Font.Bold = $false
$selection.TypeText("Phòng Kinh doanh & Marketing")
$selection.TypeParagraph()

$selection.Font.Bold = $true
$selection.TypeText("Ngày đề xuất: ")
$selection.Font.Bold = $false
$selection.TypeText("30/07/2026")
$selection.TypeParagraph()

$selection.Font.Bold = $true
$selection.TypeText("Nội dung đề nghị: ")
$selection.Font.Bold = $false
$selection.TypeText("Thanh toán tiền thưởng nhân viên xuất sắc, nhân viên TOP Khách hàng, TOP CSKH và Nhân viên Marketing xuất sắc ngày 30/07/2026.")
$selection.TypeParagraph()
$selection.TypeParagraph()

# Add Table Heading
$selection.Font.Bold = $true
$selection.Font.Size = 12
$selection.TypeText("I. BẢNG CHI TIẾT DANH SÁCH THƯỞNG")
$selection.TypeParagraph()
$selection.Font.Bold = $false
$selection.Font.Size = 11

# Add Table: 7 rows, 6 columns
$table = $doc.Tables.Add($selection.Range, 7, 6)
$table.Borders.Enable = $true

# Header formatting
$headers = @("STT", "Họ và tên", "Bộ phận", "Nội dung khen thưởng", "Số tiền (VND)", "Nguồn quỹ khấu trừ (Đề xuất)")
for ($i = 0; $i -lt 6; $i++) {
    $cell = $table.Cell(1, $i+1)
    $cell.Range.Text = $headers[$i]
    $cell.Range.Font.Bold = $true
    $cell.Range.Font.Name = "Arial"
    $cell.Range.Font.Size = 10
    $cell.Range.ParagraphFormat.Alignment = 1 # Center
    $cell.Shading.BackgroundPatternColor = 13421772 # Light Gray
}

# Populate Table Data
$data = @(
    @("1", "Lê Thị Phương", "Phòng Kinh doanh", "Thưởng Nhân viên xuất sắc", "2.000.000", "Quỹ PKD / Quỹ GDKD"),
    @("2", "Trần Thị Ngọc Anh", "Phòng Kinh doanh", "Thưởng Nhân viên TOP KH", "1.500.000", "Quỹ PKD / Quỹ GDKD"),
    @("3", "Lê Thị Phương", "Phòng Kinh doanh", "Thưởng Nhân viên TOP CSKH", "1.500.000", "Quỹ PKD / Quỹ GDKD"),
    @("4", "Trần Thị Khánh Linh", "Phòng Marketing", "Thưởng Nhân viên MKT", "2.000.000", "Quỹ Marketing"),
    @("5", "Trần Thị Minh Hằng", "Phòng Marketing", "Thưởng Nhân viên MKT", "2.000.000", "Quỹ Marketing"),
    @("", "TỔNG CỘNG", "", "", "9.000.000", "")
)

for ($rowIdx = 0; $rowIdx -lt $data.Length; $rowIdx++) {
    $rowValues = $data[$rowIdx]
    for ($colIdx = 0; $colIdx -lt $rowValues.Length; $colIdx++) {
        $cell = $table.Cell($rowIdx + 2, $colIdx + 1)
        $cell.Range.Text = $rowValues[$colIdx]
        $cell.Range.Font.Name = "Arial"
        $cell.Range.Font.Size = 10
        
        # Bold total row
        if ($rowIdx -eq ($data.Length - 1)) {
            $cell.Range.Font.Bold = $true
        }
        
        # Alignment
        if ($colIdx -eq 0) {
            $cell.Range.ParagraphFormat.Alignment = 1 # Center
        } elseif ($colIdx -eq 4) {
            $cell.Range.ParagraphFormat.Alignment = 2 # Right
        } else {
            $cell.Range.ParagraphFormat.Alignment = 0 # Left
        }
    }
}

# Move cursor after table
$doc.Characters.Last.Select()
$selection = $word.Selection
$selection.Collapse(0) # End
$selection.TypeParagraph()

# Total text and transfer method
$selection.Font.Bold = $true
$selection.TypeText("Tổng số tiền đề nghị thanh toán: ")
$selection.Font.Bold = $false
$selection.TypeText("9.000.000 VND (Bằng chữ: Chín triệu đồng chẵn).")
$selection.TypeParagraph()

$selection.Font.Bold = $true
$selection.TypeText("Phương thức thanh toán: ")
$selection.Font.Bold = $false
$selection.TypeText("Chuyển khoản qua tài khoản cá nhân của nhân viên thụ hưởng (Chi tiết số tài khoản đính kèm ở phụ lục).")
$selection.TypeParagraph()
$selection.TypeParagraph()

# Note Section
$selection.Font.Bold = $true
$selection.Font.Color = 128 # Dark Red
$selection.TypeText("Ghi chú: ")
$selection.Font.Bold = $false
$selection.Font.Color = 0
$selection.TypeText("Theo thỏa thuận quản lý quỹ khoán Tháng 6, các khoản tiền thưởng trên sẽ được phòng Kế toán chi trả và rút tương ứng từ các quỹ tạm giữ của bộ phận Kinh doanh và Marketing.")
$selection.TypeParagraph()
$selection.TypeParagraph()
$selection.TypeParagraph()

# Signature Block Heading
$selection.ParagraphFormat.Alignment = 0
$selection.Font.Bold = $true
$selection.Font.Size = 12
$selection.TypeText("II. Ý KIẾN VÀ PHÊ DUYỆT")
$selection.TypeParagraph()
$selection.TypeParagraph()

# Create a borderless table for signatures
$sigTable = $doc.Tables.Add($selection.Range, 1, 4)
$sigTable.Borders.Enable = $false

$sigHeaders = @("Người lập phiếu", "Trưởng bộ phận PKD", "Kế toán trưởng", "Ban Giám đốc phê duyệt")
for ($i = 0; $i -lt 4; $i++) {
    $cell = $sigTable.Cell(1, $i+1)
    $cell.Range.Text = $sigHeaders[$i] + "`r`n`r`n`r`n(Ký, ghi rõ họ tên)"
    $cell.Range.Font.Name = "Arial"
    $cell.Range.Font.Size = 10
    $cell.Range.Font.Bold = $true
    $cell.Range.ParagraphFormat.Alignment = 1 # Center
}

# Save
$outputPath = "d:\AI AGENT THUY\AI agent Kinh doanh\reports\PHIEU_DE_NGHI_THANH_TOAN_THUONG_30072026.docx"
$doc.SaveAs([ref]$outputPath)
$doc.Close()
$word.Quit()

Write-Output "Word document created successfully at: $outputPath"
