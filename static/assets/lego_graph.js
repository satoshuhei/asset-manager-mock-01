const legoCanvas = document.getElementById("lego-canvas");
const legoSaveButton = document.getElementById("lego-save");
const legoReloadButton = document.getElementById("lego-reload");
const legoStatus = document.getElementById("lego-status");

const loadUrl = legoCanvas.dataset.loadUrl;
const saveUrl = legoCanvas.dataset.saveUrl;

let nodes = [];
let slots = [];
let links = [];
const BLOCK_WIDTH = 180;
const BLOCK_HEIGHT = 44;
const SLOT_DEFINITIONS = [
    { type: "license", offsetX: 196, offsetY: 14 },
    { type: "consumable", offsetX: 196, offsetY: 32 },
];

function setStatus(message) {
    legoStatus.textContent = message;
    if (!message) {
        return;
    }
    setTimeout(() => {
        legoStatus.textContent = "";
    }, 3000);
}

function getCsrfToken() {
    const meta = document.querySelector("meta[name='csrf-token']");
    return meta ? meta.getAttribute("content") : "";
}

function render() {
    while (legoCanvas.firstChild) {
        legoCanvas.removeChild(legoCanvas.firstChild);
    }

    nodes.forEach((node) => {
        const block = document.createElement("div");
        block.className = `lego-block ${node.type}`;
        block.dataset.id = node.id;
        block.dataset.type = node.type;
        block.textContent = node.name;
        block.style.left = `${node.x}px`;
        block.style.top = `${node.y}px`;

        if (node.type !== "device") {
            block.addEventListener("pointerdown", (event) => startDrag(event, block));
        }

        legoCanvas.appendChild(block);
    });

    slots = buildSlots(nodes);
    renderSlots();
    applySnappedPositions();
}

function buildSlots(nodeList) {
    const generated = [];
    nodeList
        .filter((node) => node.type === "device")
        .forEach((device) => {
            SLOT_DEFINITIONS.forEach((slotDef) => {
                generated.push({
                    id: `device-${device.id}-${slotDef.type}`,
                    owner_type: "device",
                    owner_id: device.id,
                    accepts: [slotDef.type],
                    x: device.x + slotDef.offsetX,
                    y: device.y + slotDef.offsetY,
                });
            });
        });
    return generated;
}

function renderSlots() {
    slots.forEach((slot) => {
        const slotEl = document.createElement("div");
        slotEl.className = "lego-slot";
        slotEl.dataset.id = slot.id;
        slotEl.dataset.accepts = slot.accepts.join(",");
        slotEl.style.left = `${slot.x - 13}px`;
        slotEl.style.top = `${slot.y - 13}px`;
        legoCanvas.appendChild(slotEl);
    });
}

function applySnappedPositions() {
    links.forEach((link) => {
        const slot = slots.find((item) => item.id === link.slot_id);
        const node = nodes.find((item) => item.id === link.node_id);
        if (!slot || !node) {
            return;
        }
        const block = findBlockElement(node.id);
        if (!block) {
            return;
        }
        const { left, top } = getSnapPosition(block, slot);
        block.style.left = `${left}px`;
        block.style.top = `${top}px`;
        node.x = left;
        node.y = top;
    });
}

function findBlockElement(nodeId) {
    return legoCanvas.querySelector(`.lego-block[data-id='${nodeId}']`);
}

function startDrag(event, block) {
    event.preventDefault();
    const nodeId = Number(block.dataset.id);
    const node = nodes.find((item) => item.id === nodeId);
    if (!node) {
        return;
    }

    const canvasRect = legoCanvas.getBoundingClientRect();
    const blockRect = block.getBoundingClientRect();
    const offsetX = event.clientX - blockRect.left;
    const offsetY = event.clientY - blockRect.top;

    function onMove(moveEvent) {
        const nextX = Math.round(moveEvent.clientX - canvasRect.left - offsetX);
        const nextY = Math.round(moveEvent.clientY - canvasRect.top - offsetY);
        block.style.left = `${nextX}px`;
        block.style.top = `${nextY}px`;
        node.x = nextX;
        node.y = nextY;
        highlightSlot(node);
    }

    function onUp() {
        window.removeEventListener("pointermove", onMove);
        window.removeEventListener("pointerup", onUp);
        handleDrop(node, block);
        clearSlotHighlights();
    }

    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
}

function highlightSlot(node) {
    const target = findSnapSlot(node);
    legoCanvas.querySelectorAll(".lego-slot").forEach((slotEl) => {
        slotEl.classList.remove("snap-ready");
    });
    if (!target) {
        return;
    }
    const slotEl = legoCanvas.querySelector(`.lego-slot[data-id='${target.id}']`);
    if (slotEl) {
        slotEl.classList.add("snap-ready");
    }
}

function clearSlotHighlights() {
    legoCanvas.querySelectorAll(".lego-slot").forEach((slotEl) => {
        slotEl.classList.remove("snap-ready");
    });
}

function findSnapSlot(node) {
    const threshold = 60;
    let closest = null;
    let closestDist = Number.MAX_SAFE_INTEGER;

    slots.forEach((slot) => {
        if (!slot.accepts.includes(node.type)) {
            return;
        }
        const dx = slot.x - (node.x + BLOCK_WIDTH / 2);
        const dy = slot.y - (node.y + BLOCK_HEIGHT / 2);
        const dist = Math.hypot(dx, dy);
        if (dist < threshold && dist < closestDist) {
            closest = slot;
            closestDist = dist;
        }
    });

    return closest;
}

function getSnapPosition(block, slot) {
    return {
        left: slot.x - BLOCK_WIDTH / 2,
        top: slot.y - BLOCK_HEIGHT / 2,
    };
}

function handleDrop(node, block) {
    const slot = findSnapSlot(node);
    if (!slot) {
        removeLink(node.id);
        return;
    }

    const isTaken = links.some((link) => link.slot_id === slot.id && link.node_id !== node.id);
    if (isTaken) {
        setStatus("そのスロットは使用中です。");
        return;
    }

    const snap = getSnapPosition(block, slot);
    const snappedLeft = Math.round(snap.left);
    const snappedTop = Math.round(snap.top);
    block.style.left = `${snappedLeft}px`;
    block.style.top = `${snappedTop}px`;
    node.x = snappedLeft;
    node.y = snappedTop;

    links = links.filter((link) => link.node_id !== node.id);
    links.push({ slot_id: slot.id, node_id: node.id });
}

function removeLink(nodeId) {
    links = links.filter((link) => link.node_id !== nodeId);
}

async function loadGraph() {
    const response = await fetch(loadUrl);
    const data = await response.json();
    nodes = data.nodes || [];
    slots = data.slots || [];
    links = data.links || [];
    render();
}

async function saveGraph() {
    const payload = {
        nodes,
        slots,
        links,
    };
    const response = await fetch(saveUrl, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": getCsrfToken(),
        },
        body: JSON.stringify(payload),
    });

    if (!response.ok) {
        setStatus("保存に失敗しました。");
        return;
    }

    setStatus("保存しました。");
    await loadGraph();
}

legoSaveButton.addEventListener("click", saveGraph);
legoReloadButton.addEventListener("click", loadGraph);

loadGraph();
