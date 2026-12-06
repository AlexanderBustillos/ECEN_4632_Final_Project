/**
 * @file face.ts
 * @description Control facial movements
 */

import { index } from "./graphics_index.js";

const container = document.getElementById("face")!;

export function show(img: keyof typeof index) {
    if (container.dataset.img === img) return; // No change; Do nothing!
    container.dataset.img = img;

    // Get/create image element iff required
    let imgEl = container.querySelector<HTMLImageElement>(".face-img-full");
    if (!imgEl) {
        imgEl = document.createElement("img");
        imgEl.classList.add("face-img-full");
        container.append(imgEl);
    }

    // Default to "missing" image
    if (!Object.hasOwn(index, img)) {
        img = "missing";
    }

    // Update image URL
    imgEl.src = index[img];
}
