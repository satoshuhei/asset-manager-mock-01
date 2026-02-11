const canvas = document.getElementById("slot-magnet-canvas");
const saveButton = document.getElementById("slot-magnet-save");
const reloadButton = document.getElementById("slot-magnet-reload");
const statusLabel = document.getElementById("slot-magnet-status");

const loadUrl = canvas.dataset.loadUrl;
const saveUrl = canvas.dataset.saveUrl;

let nodes = [];
let slots = [];
let slotItems = new Map();
let nodeSlotMap = new Map();
let slotMap = new Map();
let nodeMap = new Map();
let debugTimer = null;

const BLOCK_WIDTH = 150;
const BLOCK_HEIGHT = 64;
const SLOT_PADDING = 10;
const SLOT_GAP = 6;
const SLOT_TITLE_HEIGHT = 18;
const MAGNET_DISTANCE = 40;

const SLOT_LABELS = {
    device_slot: "デバイス",
    license_slot: "ライセンス",
    consumable_slot: "消耗品",
};

function setStatus(message) {
    statusLabel.textContent = message;
    if (!message) {
        return;
    }
    setTimeout(() => {
        statusLabel.textContent = "";
    }, 3000);
}

function setDebug(message) {
    if (!message) {
        statusLabel.textContent = "";
        return;
    }
    statusLabel.textContent = message;
    if (debugTimer) {
        clearTimeout(debugTimer);
    }
    debugTimer = setTimeout(() => {
        statusLabel.textContent = "";
        debugTimer = null;
    }, 500);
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
        attrs: Array.isArray(node.attrs) ? node.attrs.slice(0, 5) : [],
    }));
    slots = slots.map((slot) => ({
        ...slot,
        type: normalizeType(slot.type),
        accepts: (slot.accepts || []).map((item) => normalizeType(item)),
        items: Array.isArray(slot.items) ? slot.items.slice() : [],
    }));
}

function nodeKey(type, id) {
    return `${type}:${id}`;
}

function parseNodeKey(key) {
    const [type, rawId] = key.split(":");
    return { type, id: Number(rawId) };
}

function rebuildMaps() {
    slotItems = new Map();
    nodeSlotMap = new Map();
    slotMap = new Map();
    nodeMap = new Map();

    slots.forEach((slot) => {
        slotMap.set(slot.id, slot);
        const slotType = slot.accepts[0];
        const keys = slot.items.map((id) => nodeKey(slotType, id));
        slotItems.set(slot.id, keys);
    });

    nodes.forEach((node) => {
        nodeMap.set(nodeKey(node.type, node.id), node);
    });

    slotItems.forEach((items, slotId) => {
        items.forEach((key) => {
            nodeSlotMap.set(key, slotId);
        });
    });
}

function render() {
    while (canvas.firstChild) {
        canvas.removeChild(canvas.firstChild);
    }

    slots.forEach((slot) => {
        const slotEl = document.createElement("div");
        slotEl.className = "slot-magnet-slot";
        slotEl.dataset.id = slot.id;
        slotEl.dataset.type = slot.type;
        slotEl.style.left = `${slot.x}px`;
        slotEl.style.top = `${slot.y}px`;
        slotEl.style.width = `${slot.w}px`;
        slotEl.style.height = `${slot.h}px`;

        const title = document.createElement("div");
        title.className = "slot-magnet-slot-title";
        const label = SLOT_LABELS[slot.type] || slot.type;
        title.textContent = `${label} 用`;
        slotEl.appendChild(title);

        canvas.appendChild(slotEl);
    });

    nodes.forEach((node) => {
        const block = document.createElement("div");
        block.className = `slot-magnet-block ${node.type}`;
        block.dataset.key = nodeKey(node.type, node.id);
        block.dataset.id = node.id;
        block.dataset.type = node.type;
        const nameEl = document.createElement("div");
        nameEl.className = "slot-magnet-name";
        nameEl.textContent = node.name;
        block.appendChild(nameEl);

        const metaEl = document.createElement("div");
        metaEl.className = "slot-magnet-meta";
        node.attrs.forEach((item) => {
            const line = document.createElement("div");
            line.className = "slot-magnet-meta-line";
            line.textContent = item;
            metaEl.appendChild(line);
        });
        block.appendChild(metaEl);
        block.style.left = `${node.x}px`;
        block.style.top = `${node.y}px`;
        block.addEventListener("pointerdown", (event) => startDrag(event, block));
        canvas.appendChild(block);
    });

    applySlotPlacements();
}

function applySlotPlacements() {
    slotItems.forEach((items, slotId) => {
        const slot = slotMap.get(slotId);
        if (!slot) {
            return;
        }
        items.forEach((key, index) => {
            positionNodeInSlot(slot, key, index);
        });
    });
}

function positionNodeInSlot(slot, key, index) {
    const node = nodeMap.get(key);
    if (!node) {
        return;
    }
    const block = findBlockElement(key);
    if (!block) {
        return;
    }
    const left = Math.round(slot.x + (slot.w - BLOCK_WIDTH) / 2);
    const top = Math.round(
        slot.y + SLOT_PADDING + SLOT_TITLE_HEIGHT + index * (BLOCK_HEIGHT + SLOT_GAP)
    );
    block.style.left = `${left}px`;
    block.style.top = `${top}px`;
    node.x = left;
    node.y = top;
}

function findBlockElement(key) {
    return canvas.querySelector(`.slot-magnet-block[data-key='${key}']`);
}

function clearSlotHighlights() {
    canvas.querySelectorAll(".slot-magnet-slot").forEach((slotEl) => {
        slotEl.classList.remove("snap-ready");
        slotEl.classList.remove("invalid");
    });
}

function highlightSlot(slot, state) {
    const slotEl = canvas.querySelector(`.slot-magnet-slot[data-id='${slot.id}']`);
    if (!slotEl) {
        return;
    }
    slotEl.classList.remove("snap-ready");
    slotEl.classList.remove("invalid");
    slotEl.classList.add(state);
}

function detachNode(key) {
    const slotId = nodeSlotMap.get(key);
    if (!slotId) {
        return;
    }
    const items = slotItems.get(slotId) || [];
    slotItems.set(
        slotId,
        items.filter((itemKey) => itemKey !== key)
    );
    nodeSlotMap.delete(key);
    reflowSlot(slotId);
}

function attachNodeToSlot(key, slotId) {
    const currentSlotId = nodeSlotMap.get(key);
    if (currentSlotId && currentSlotId !== slotId) {
        detachNode(key);
    }

    const items = slotItems.get(slotId) || [];
    if (!items.includes(key)) {
        items.push(key);
        slotItems.set(slotId, items);
    }
    nodeSlotMap.set(key, slotId);
}

function reflowSlot(slotId) {
    const slot = slotMap.get(slotId);
    if (!slot) {
        return;
    }
    const items = slotItems.get(slotId) || [];
    items.forEach((key, index) => {
        positionNodeInSlot(slot, key, index);
    });
}

function distanceToCenter(node, slot) {
    const nodeCenterX = node.x + BLOCK_WIDTH / 2;
    const nodeCenterY = node.y + BLOCK_HEIGHT / 2;
    const slotCenterX = slot.x + slot.w / 2;
    const slotCenterY = slot.y + slot.h / 2;
    return Math.hypot(slotCenterX - nodeCenterX, slotCenterY - nodeCenterY);
}

function findNearestSlot(node, acceptOnly = true) {
    let closest = null;
    let closestDist = Number.MAX_SAFE_INTEGER;

    slots.forEach((slot) => {
        if (acceptOnly && !slot.accepts.includes(node.type)) {
            return;
        }
        const dist = distanceToCenter(node, slot);
        if (dist < closestDist) {
            closest = slot;
            closestDist = dist;
        }
    });

    return { slot: closest, dist: closestDist };
}

function startDrag(event, block) {
    event.preventDefault();
    const key = block.dataset.key;
    const node = nodeMap.get(key);
    if (!node) {
        return;
    }

    const originSlotId = nodeSlotMap.get(key);
    const originSlot = originSlotId ? slotMap.get(originSlotId) : null;
    let magnetEnabled = !originSlotId;
    if (originSlotId) {
        detachNode(key);
    }

    const canvasRect = canvas.getBoundingClientRect();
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

        if (!magnetEnabled && originSlot) {
            if (distanceToRect(node, originSlot) > 0) {
                magnetEnabled = true;
            }
        }

        if (!magnetEnabled) {
            clearSlotHighlights();
            return;
        }

        const result = findNearestSlot(node, true);
        const nearestAny = findNearestSlot(node, false);
        clearSlotHighlights();
        if (result.slot) {
            setDebug(`距離:${Math.round(result.dist)} / 閾値:${MAGNET_DISTANCE}`);
        } else if (nearestAny.slot) {
            setDebug(`距離:${Math.round(nearestAny.dist)} / 閾値:${MAGNET_DISTANCE}`);
        }
        if (result.slot && result.dist <= MAGNET_DISTANCE) {
            attachNodeToSlot(key, result.slot.id);
            highlightSlot(result.slot, "snap-ready");
            const items = slotItems.get(result.slot.id) || [];
            const index = items.indexOf(key);
            positionNodeInSlot(result.slot, key, index);
            return;
        }

        if (nearestAny.slot) {
            highlightSlot(nearestAny.slot, "invalid");
        }

        detachNode(key);
    }

    function onUp() {
        window.removeEventListener("pointermove", onMove);
        window.removeEventListener("pointerup", onUp);
        clearSlotHighlights();
        const slotId = nodeSlotMap.get(key);
        if (slotId) {
            reflowSlot(slotId);
        }
    }

    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
}

async function loadGraph() {
    const response = await fetch(loadUrl);
    const data = await response.json();
    nodes = data.nodes || [];
    slots = data.slots || [];
    normalizeData();
    rebuildMaps();
    render();
}

async function saveGraph() {
    const payload = {
        slots: slots.map((slot) => {
            const items = (slotItems.get(slot.id) || [])
                .map((key) => parseNodeKey(key))
                .filter((item) => item.type === slot.accepts[0])
                .map((item) => item.id);
            return {
                slot_id: slot.id,
                type: slot.type,
                items,
            };
        }),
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

saveButton.addEventListener("click", saveGraph);
reloadButton.addEventListener("click", loadGraph);

loadGraph();
