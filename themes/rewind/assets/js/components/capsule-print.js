import { actionButton } from "../utils/dom-utils.js";

/** Offer the browser's native print dialog without adding a PDF dependency. */
export class RewindCapsulePrint extends HTMLElement {
    /** Add a print button, leaving the native browser menu usable without scripts. */
    connectedCallback() {
        if (this.enhanced) return;
        const button = actionButton("Print / save PDF");
        button.addEventListener("click", this.printCapsule);
        this.append(button);
        this.enhanced = true;
    }

    /** Open the browser's print dialog using the dedicated print stylesheet. */
    printCapsule = () => {
        window.print();
    };
}
