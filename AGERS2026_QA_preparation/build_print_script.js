// Print-ready speaking script from narration_script_source.md: large type, one sentence per line,
// generous spacing and a wide right margin for highlighting and pencil notes. Text kept verbatim.
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, BorderStyle, Footer, PageNumber, AlignmentType } = require("docx");
const src = fs.readFileSync(__dirname + "/narration_script_source.md", "utf8").split("\n");
const F = "Arial";
const kids = [new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: "AGERS 2026 · Speaking script", font: F, size: 32, bold: true, color: "1F4E79" })] }),
  new Paragraph({ spacing: { after: 240 }, children: [new TextRun({ text: "Paper ID 1571358824 · 12 slides · about 10 minutes", font: F, size: 22, color: "595959" })] })];
let first = true;
for (const line of src) {
  const t = line.trim();
  if (!t || t.startsWith("# ")) continue;
  if (t.startsWith("## ")) {
    kids.push(new Paragraph({ pageBreakBefore: false, keepNext: true, spacing: { before: first ? 120 : 360, after: 160 },
      border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "1F4E79", space: 4 } },
      children: [new TextRun({ text: t.slice(3), font: F, size: 26, bold: true, color: "1F4E79" })] }));
    first = false; continue;
  }
  kids.push(new Paragraph({ spacing: { after: 140, line: 360 }, children: [new TextRun({ text: t, font: F, size: 28 })] }));
}
const doc = new Document({ creator: "Mukul Maravi", title: "AGERS 2026 speaking script",
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 2835 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
      new TextRun({ text: "Speaking script · page ", font: F, size: 16, color: "808080" }), new TextRun({ children: [PageNumber.CURRENT], font: F, size: 16, color: "808080" })] })] }) },
    children: kids }] });
Packer.toBuffer(doc).then(b => { fs.writeFileSync(__dirname + "/AGERS2026_Speaking_Script_PRINT.docx", b); console.log("ok"); });
