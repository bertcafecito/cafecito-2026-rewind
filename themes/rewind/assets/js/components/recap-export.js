import { makeElement } from "../utils/dom-utils.js";

const palette = ["#f9c786", "#dfebd9", "#f0bca8", "#c9b7d9", "#b9dbdf"];

/** Wrap plain text without clipping long words or repository names. */
function wrapText(context, text, width) {
    const lines = [];
    let line = "";
    for (const word of text.split(/\s+/)) {
        if (line && context.measureText(`${line} ${word}`).width > width) {
            lines.push(line);
            line = "";
        }
        for (const character of word) {
            if (line && context.measureText(line + character).width > width) {
                lines.push(line);
                line = "";
            }
            line += character;
        }
        line += " ";
    }
    if (line.trim()) lines.push(line.trim());
    return lines;
}

/** Draw wrapped text on successive baselines. */
function drawLines(context, lines, x, y, lineHeight) {
    lines.forEach((line, index) => context.fillText(line, x, y + lineHeight * index));
}

/** Render a self-contained, legible social card from the live recap data. */
function renderCard(section) {
    const canvas = document.createElement("canvas");
    canvas.width = 1200;
    const context = canvas.getContext("2d");
    const rows = [...section.querySelectorAll("[data-recap-row]")];
    const title = section.dataset.recapTitle;
    const scope = section.querySelector("[data-recap-scope]")?.textContent.trim() ?? "";
    context.font = "bold 56px system-ui";
    const titleLines = wrapText(context, title, 1060);
    context.font = "34px system-ui";
    const entries = rows.map(row => ({
        label: wrapText(context, row.dataset.label, 1020),
        value: wrapText(context, row.dataset.value, 1020)
    }));
    context.font = "27px system-ui";
    const scopeLines = wrapText(context, scope, 1060);
    canvas.height = 170 + titleLines.length * 68
        + entries.reduce((total, row) => total + 44 * (row.label.length + row.value.length) + 48, 0)
        + scopeLines.length * 36 + 110;
    context.fillStyle = "#39271f";
    context.fillRect(0, 0, canvas.width, canvas.height);
    context.fillStyle = "#f9c786";
    context.font = "bold 30px system-ui";
    context.fillText("CAFECITO · 2026 REWIND", 70, 65);
    context.fillStyle = "#fffaf2";
    context.font = "bold 56px system-ui";
    drawLines(context, titleLines, 70, 135, 68);
    let y = 170 + titleLines.length * 68;
    entries.forEach((row, index) => {
        context.fillStyle = palette[index % palette.length];
        context.fillRect(70, y - 28, 10, 44 * (row.label.length + row.value.length));
        context.font = "34px system-ui";
        context.fillStyle = "#fffaf2";
        drawLines(context, row.label, 100, y, 44);
        y += 44 * row.label.length;
        context.font = "bold 34px system-ui";
        context.fillStyle = "#f9c786";
        drawLines(context, row.value, 100, y, 44);
        y += 44 * row.value.length + 48;
    });
    context.font = "27px system-ui";
    context.fillStyle = "#fffaf2";
    drawLines(context, scopeLines, 70, y, 36);
    return canvas;
}

/** Progressive, browser-only PNG download for a recap section. */
export class RewindRecapExport extends HTMLElement {
    /** Mount the labeled download button and accessible status. */
    connectedCallback() {
        if (this.querySelector("button")) return;
        const button = makeElement("button", "recap-export", "Download recap PNG");
        button.type = "button";
        const status = makeElement("span", "recap-download-status");
        status.setAttribute("role", "status");
        button.addEventListener("click", () => {
            try {
                const canvas = renderCard(this.closest("[data-recap-title]"));
                canvas.toBlob(blob => {
                    if (!blob) {
                        status.textContent = "Could not create the PNG.";
                        return;
                    }
                    const url = URL.createObjectURL(blob);
                    const link = document.createElement("a");
                    link.href = url;
                    link.download = `cafecito-2026-${this.dataset.filename}.png`;
                    link.click();
                    setTimeout(() => URL.revokeObjectURL(url), 1000);
                    status.textContent = "PNG generated.";
                }, "image/png");
            } catch {
                status.textContent = "Could not create the PNG.";
            }
        });
        this.append(button, status);
    }
}
