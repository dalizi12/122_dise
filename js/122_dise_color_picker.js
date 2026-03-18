import { app } from "../../scripts/app.js";

function normalizeHexColor(value) {
    if (typeof value !== "string") return null;
    const s = value.trim();
    if (!s.startsWith("#")) return null;
    if (s.length === 4) {
        const r = s[1], g = s[2], b = s[3];
        return `#${r}${r}${g}${g}${b}${b}`;
    }
    if (s.length >= 7) return s.slice(0, 7);
    return null;
}

app.registerExtension({
    name: "122_dise.colorPicker",
    async beforeRegisterNodeDef(nodeType, nodeData, app) {
        if (nodeData?.name !== "122_dise_fill_transparent_bg") return;

        const onNodeCreated = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            const r = onNodeCreated?.apply(this, arguments);
            const widget = this.widgets?.find((w) => w.name === "bg_color");
            if (!widget?.inputEl) return r;

            const parent = widget.inputEl.parentElement;
            if (!parent) return r;

            const picker = document.createElement("input");
            picker.type = "color";
            picker.style.marginLeft = "6px";
            picker.style.height = "24px";
            picker.style.padding = "0";

            const initial = normalizeHexColor(widget.value) ?? "#ffffff";
            picker.value = initial;
            parent.appendChild(picker);

            const setWidget = (v) => {
                widget.value = v;
                widget.inputEl.value = v;
                if (typeof widget.callback === "function") {
                    widget.callback(v);
                }
            };

            picker.addEventListener("input", () => {
                setWidget(picker.value);
            });

            widget.inputEl.addEventListener("input", () => {
                const hex = normalizeHexColor(widget.inputEl.value);
                if (hex) picker.value = hex;
            });

            return r;
        };
    },
});

