$word = New-Object -ComObject Word.Application
$word.Visible = $false
$doc = $word.Documents.Add()

# Margins (72 points = 1 inch)
$doc.PageSetup.TopMargin = 72
$doc.PageSetup.BottomMargin = 72
$doc.PageSetup.LeftMargin = 72
$doc.PageSetup.RightMargin = 72

$selection = $word.Selection

# Title Style
$selection.ParagraphFormat.Alignment = 1 # Center
$selection.ParagraphFormat.SpaceAfter = 12
$selection.Font.Name = "Arial"
$selection.Font.Size = 16
$selection.Font.Bold = $true
$selection.Font.Color = 8388608 # Dark Blue
$selection.TypeText("BÁO CÁO TỔNG HỢP QUỸ KHOÁN - THÁNG 6")
$selection.TypeParagraph()

# Reset Selection Format for body text
$selection.ParagraphFormat.Alignment = 0 # Left
$selection.ParagraphFormat.SpaceAfter = 6
$selection.Font.Size = 11
$selection.Font.Bold = $false
$selection.Font.Color = 0 # Black
$selection.TypeText("Kính gửi Anh/Chị, dưới đây là bảng tổng hợp chi tiết quỹ khoán của Phòng Kinh doanh trong Tháng 6 với các số liệu được phân bổ chi tiết theo từng bộ phận, bao gồm quỹ của Ban Giám đốc Kinh doanh (GDKD), Quỹ Marketing và Quỹ của các Phòng Kinh doanh thành viên (PKD 1, PKD 2, PKD 3).")
$selection.TypeParagraph()
$selection.TypeParagraph()

# Add Table Heading
$selection.Font.Bold = $true
$selection.Font.Size = 12
$selection.TypeText("I. BẢNG TỔNG HỢP CHI TIẾT CÁC BỘ PHẬN")
$selection.TypeParagraph()
$selection.Font.Bold = $false
$selection.Font.Size = 11

# Add Table: 7 rows, 6 columns
$table = $doc.Tables.Add($selection.Range, 7, 6)
$table.Borders.Enable = $true

# Header formatting
$headers = @("STT", "Bộ phận / Hạng mục", "Thưởng Team (VND)", "Quỹ dự phòng QL (VND)", "Tổng cộng (VND)", "Tỷ lệ")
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
    @("1", "Ban Giám đốc Kinh doanh (GDKD)", "-", "-", "24.068.690,52", "19,38%"),
    @("2", "Quỹ Marketing", "-", "-", "3.884.750,63", "3,13%"),
    @("3", "Phòng Kinh doanh 1 (PKD 1)", "14.291.282,91", "21.049.040,97", "35.340.323,88", "28,46%"),
    @("4", "Phòng Kinh doanh 2 (PKD 2)", "9.194.018,78", "29.478.733,22", "38.672.752,00", "31,14%"),
    @("5", "Phòng Kinh doanh 3 (PKD 3)", "13.056.152,04", "9.168.346,81", "22.224.498,85", "17,89%"),
    @("", "TỔNG CỘNG", "36.541.453,73", "59.696.121,00", "124.191.015,88", "100,00%")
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
        if ($colIdx -eq 0 -or $colIdx -eq 5) {
            $cell.Range.ParagraphFormat.Alignment = 1 # Center
        } elseif ($colIdx -eq 1) {
            $cell.Range.ParagraphFormat.Alignment = 0 # Left
        } else {
            $cell.Range.ParagraphFormat.Alignment = 2 # Right
        }
    }
}

# Move cursor after table
$doc.Characters.Last.Select()
$selection = $word.Selection
$selection.Collapse(0) # End
$selection.TypeParagraph()
$selection.TypeParagraph()

# Add Section II: Analysis
$selection.Font.Bold = $true
$selection.Font.Size = 12
$selection.TypeText("II. PHÂN TÍCH CƠ CẤU QUỸ KHOÁN")
$selection.TypeParagraph()
$selection.Font.Bold = $false
$selection.Font.Size = 11

$selection.Font.Bold = $true
$selection.TypeText("1. Phân chia theo mục đích sử dụng")
$selection.TypeParagraph()
$selection.Font.Bold = $false

$selection.TypeText("  - Quỹ phân bổ trực tiếp cho các PKD (PKD 1, 2, 3): 96.237.574,73 VND (Chiếm 77,49% tổng ngân sách)")
$selection.TypeParagraph()
$selection.TypeText("  - Thưởng Team (Khen thưởng doanh số trực tiếp): 36.541.453,73 VND (Chiếm 37,97% quỹ các PKD)")
$selection.TypeParagraph()
$selection.TypeText("  - Quỹ dự phòng của quản lý (Chi phí phát sinh/dự phòng): 59.696.121,00 VND (Chiếm 62,03% quỹ các PKD)")
$selection.TypeParagraph()
$selection.TypeParagraph()

$selection.Font.Bold = $true
$selection.TypeText("2. Quỹ điều hành và xúc tiến chung")
$selection.TypeParagraph()
$selection.Font.Bold = $false

$selection.TypeText("  - Tổng quỹ GDKD: 24.068.690,52 VND (Chiếm 19,38% tổng ngân sách)")
$selection.TypeParagraph()
$selection.TypeText("  - Quỹ Marketing: 3.884.750,63 VND (Chiếm 3,13% tổng ngân sách)")
$selection.TypeParagraph()
$selection.TypeParagraph()

$selection.Font.Bold = $true
$selection.TypeText("3. Chi tiết theo từng Phòng Kinh doanh (PKD)")
$selection.TypeParagraph()
$selection.Font.Bold = $false

# Add Ghi chú
$selection.Font.Bold = $true
$selection.Font.Color = 128 # Dark Red / Maroon (wdColorDarkRed)
$selection.TypeText("Ghi chú: ")
$selection.Font.Bold = $false
$selection.Font.Color = 0 # Black
$selection.TypeText("Tất cả các khoản quỹ khoán trên sẽ do phòng Kế toán tạm giữ. Khi có đề nghị thanh toán hoặc yêu cầu rút tiền từ phía PKD, phòng Kế toán sẽ thực hiện chi trả và rút trả tương ứng theo giới hạn quỹ tạm giữ của từng bộ phận.")
$selection.TypeParagraph()
$selection.TypeParagraph()

$selection.TypeText("  - Phòng Kinh doanh 1 (PKD 1): Chiếm 28,46% tổng ngân sách phòng kinh doanh. Cơ cấu: Thưởng team chiếm 40,44% và Quỹ dự phòng quản lý chiếm 59,56% trong tổng quỹ PKD 1.")
$selection.TypeParagraph()
$selection.TypeText("  - Phòng Kinh doanh 2 (PKD 2): Chiếm 31,14% tổng ngân sách phòng kinh doanh. Cơ cấu: Thưởng team chiếm 23,77% và Quỹ dự phòng quản lý chiếm 76,23% trong tổng quỹ PKD 2. Đây là bộ phận được phân bổ quỹ khoán lớn nhất trong tháng 6.")
$selection.TypeParagraph()
$selection.TypeText("  - Phòng Kinh doanh 3 (PKD 3): Chiếm 17,89% tổng ngân sách phòng kinh doanh. Cơ cấu: Thưởng team chiếm 58,75% và Quỹ dự phòng quản lý chiếm 41,25% trong tổng quỹ PKD 3.")
$selection.TypeParagraph()

# Save
$outputPath = "d:\AI AGENT THUY\AI agent Kinh doanh\reports\TONG_HOP_QUY_KHOAN_THANG_6.docx"
$doc.SaveAs([ref]$outputPath)
$doc.Close()
$word.Quit()

Write-Output "Word document created successfully at: $outputPath"
