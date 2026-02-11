const slotCanvas = document.getElementById("slot-canvas");
const slotSaveButton = document.getElementById("slot-save");
const slotReloadButton = document.getElementById("slot-reload");
const slotStatus = document.getElementById("slot-status");

const loadUrl = slotCanvas.dataset.loadUrl;
const saveUrl = slotCanvas.dataset.saveUrl;

let nodes = [];
let slots = [];
let placements = [];

const BLOCK_WIDTH = 150;
const BLOCK_HEIGHT = 36;
const SNAP_THRESHOLD = 120;
const SLOT_PADDING = 10;
const SLOT_GAP = 10;

function setStatus(message) {
    slotStatus.textContent = message;
    if (!message) {
        return;
    }
    setTimeout(() => {
        slotStatus.textContent = "";
    }, 3000);
}

function getCsrfToken() {
    const meta = document.querySelector("meta[name='csrf-token']");
    return meta ? meta.getAttribute("content") : "";
}

function normalizeType(value) {
    return String(value || "").trim().toLowerCase();
}

function normalizeData() {
    nodes = nodes.map((node) => ({
        ...node,
        type: normalizeType(node.type),
    }));
    slots = slots.map((slot) => ({
        ...slot,
        accepts: (slot.accepts || []).map((item) => normalizeType(item)),
    }));
}

function render() {
    while (slotCanvas.firstChild) {
        slotCanvas.removeChild(slotCanvas.firstChild);
    }

    slots.forEach((slot) => {
        const slotEl = document.createElement("div");
        slotEl.className = "slot-box";
        slotEl.dataset.id = slot.id;
        slotEl.dataset.accepts = slot.accepts.join(",");
        slotEl.style.left = `${slot.x}px`;
        slotEl.style.top = `${slot.y}px`;
        slotEl.style.width = `${slot.w}px`;
        slotEl.style.height = `${slot.h}px`;

        const title = document.createElement("div");
        title.className = "slot-box-title";
        title.textContent = slot.accepts.join("/") + " 用";
        slotEl.appendChild(title);
        slotEl.addEventListener("pointerdown", (event) => startSlotDrag(event, slotEl));
        slotCanvas.appendChild(slotEl);
    });

    nodes.forEach((node) => {
        const block = document.createElement("div");
        block.className = `slot-block ${node.type}`;
        block.dataset.id = node.id;
        block.dataset.type = node.type;
        block.textContent = node.name;
        block.style.left = `${node.x}px`;
        block.style.top = `${node.y}px`;

        if (node.type !== "device") {
            block.addEventListener("pointerdown", (event) => startDrag(event, block));
        }

        slotCanvas.appendChild(block);
    });

    applyPlacements();
}

function applyPlacements() {
    const slotCounts = new Map();
    placements.forEach((placement) => {
        const slot = slots.find((item) => item.id === placement.slot_id);
        const node = nodes.find((item) => item.id === placement.node_id);
        if (!slot || !node) {
            return;
        }
        const block = findBlockElement(node.id);
        if (!block) {
            return;
        }
        const index = slotCounts.get(slot.id) || 0;
        const { left, top } = getPlacementPosition(slot, index);
        slotCounts.set(slot.id, index + 1);
        block.style.left = `${left}px`;
        block.style.top = `${top}px`;
        node.x = left;
        node.y = top;
    });
}

function findBlockElement(nodeId) {
    return slotCanvas.querySelector(`.slot-block[data-id='${nodeId}']`);
}

function startSlotDrag(event, slotEl) {
    event.preventDefault();
    const slotId = slotEl.dataset.id;
    const slot = slots.find((item) => item.id === slotId);
    if (!slot) {
        return;
    }

    const canvasRect = slotCanvas.getBoundingClientRect();
    const slotRect = slotEl.getBoundingClientRect();
    const offsetX = event.clientX - slotRect.left;
    const offsetY = event.clientY - slotRect.top;

    function onMove(moveEvent) {
        const nextX = Math.round(moveEvent.clientX - canvasRect.left - offsetX);
        const nextY = Math.round(moveEvent.clientY - canvasRect.top - offsetY);
        slotEl.style.left = `${nextX}px`;
        slotEl.style.top = `${nextY}px`;
        slot.x = nextX;
        slot.y = nextY;
    }

    function onUp() {
        window.removeEventListener("pointermove", onMove);
        window.removeEventListener("pointerup", onUp);
        snapSlotPlacements(slot.id);
    }

    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
}

function snapSlotPlacements(slotId) {
    const slot = slots.find((item) => item.id === slotId);
    if (!slot) {
        return;
    }

    const slotPlacements = placements
        .filter((item) => item.slot_id === slotId)
        .map((placement) => ({
            placement,
            node: nodes.find((item) => item.id === placement.node_id),
        }))
        .filter((item) => item.node)
        .sort((a, b) => a.node.y - b.node.y);

    slotPlacements.forEach((item, index) => {
        const node = item.node;
        const block = findBlockElement(node.id);
        if (!block) {
            return;
        }
        const { left, top } = getPlacementPosition(slot, index);
        block.style.left = `${left}px`;
        block.style.top = `${top}px`;
        node.x = left;
        node.y = top;
    });
}

function startDrag(event, block) {
    event.preventDefault();
    const nodeId = Number(block.dataset.id);
    const node = nodes.find((item) => item.id === nodeId);
    if (!node) {
        return;
    }

    const canvasRect = slotCanvas.getBoundingClientRect();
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
    const accepting = findNearestSlot(node, (slot) => slot.accepts.includes(node.type)).slot;
    const nearest = findNearestSlot(node, () => true).slot;
    slotCanvas.querySelectorAll(".slot-box").forEach((slotEl) => {
        slotEl.classList.remove("snap-ready");
        slotEl.classList.remove("invalid");
    });

    if (!accepting) {
        if (nearest) {
            const nearestEl = slotCanvas.querySelector(`.slot-box[data-id='${nearest.id}']`);
            if (nearestEl) {
                nearestEl.classList.add("invalid");
            }
        }
        return;
    }

    const slotEl = slotCanvas.querySelector(`.slot-box[data-id='${accepting.id}']`);
    if (!slotEl) {
        return;
    }

    slotEl.classList.add("snap-ready");
}

function clearSlotHighlights() {
    slotCanvas.querySelectorAll(".slot-box").forEach((slotEl) => {
        slotEl.classList.remove("snap-ready");
        slotEl.classList.remove("invalid");
    });
}

function findNearestSlot(node, filterFn) {
    let closest = null;
    let closestDist = Number.MAX_SAFE_INTEGER;

    slots.forEach((slot) => {
        if (filterFn && !filterFn(slot)) {
            return;
        }
        const slotCenterX = slot.x + slot.w / 2;
        const slotCenterY = slot.y + slot.h / 2;
        const nodeCenterX = node.x + BLOCK_WIDTH / 2;
        const nodeCenterY = node.y + BLOCK_HEIGHT / 2;
        const dist = Math.hypot(slotCenterX - nodeCenterX, slotCenterY - nodeCenterY);
        if (dist < SNAP_THRESHOLD && dist < closestDist) {
            closest = slot;
            closestDist = dist;
        }
    });

    return { slot: closest, dist: closestDist };
}

function getPlacementPosition(slot, index) {
    const baseLeft = slot.x + Math.round((slot.w - BLOCK_WIDTH) / 2);
    const baseTop = slot.y + SLOT_PADDING + 16;
    const top = baseTop + index * (BLOCK_HEIGHT + SLOT_GAP);
    return {
        left: Math.round(baseLeft),
        top: Math.round(top),
    };
}

function countInSlot(slotId, excludeNodeId) {
    return placements.filter(
        (item) => item.slot_id === slotId && item.node_id !== excludeNodeId
    ).length;
}

function handleDrop(node, block) {
    const accepting = findNearestSlot(node, (slot) => slot.accepts.includes(node.type));
    const nearest = findNearestSlot(node, () => true);

    if (!accepting.slot) {
        if (nearest.slot) {
            setStatus("型が合わないため吸着できません。");
        }
        removePlacement(node.id);
        return;
    }

    const slot = accepting.slot;
    const index = countInSlot(slot.id, node.id);
    const snap = getPlacementPosition(slot, index);
    block.style.left = `${snap.left}px`;
    block.style.top = `${snap.top}px`;
    node.x = snap.left;
    node.y = snap.top;

    placements = placements.filter((item) => item.node_id !== node.id);
    placements.push({ slot_id: slot.id, node_id: node.id });
}

function removePlacement(nodeId) {
    placements = placements.filter((item) => item.node_id !== nodeId);
}

async function loadGraph() {
    const response = await fetch(loadUrl);
    const data = await response.json();
    nodes = data.nodes || [];
    slots = data.slots || [];
    placements = data.placements || [];
    normalizeData();
    render();
}

async function saveGraph() {
    const payload = {
        nodes,
        slots,
        placements,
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

slotSaveButton.addEventListener("click", saveGraph);
slotReloadButton.addEventListener("click", loadGraph);

loadGraph();
