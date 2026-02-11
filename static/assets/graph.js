const canvas = document.getElementById("graph-canvas");
const linesLayer = document.getElementById("graph-lines");
const loadUrl = canvas.dataset.loadUrl;
const saveUrl = canvas.dataset.saveUrl;
const statusEl = document.getElementById("status");
const plumb = window.jsPlumb ? window.jsPlumb.getInstance() : null;

const addButton = document.getElementById("add-node");
const saveButton = document.getElementById("save-graph");
const reloadButton = document.getElementById("reload-graph");
const undoButton = document.getElementById("undo-link");
const typeSelect = document.getElementById("node-type");
const nameInput = document.getElementById("node-name");
const filterToggles = Array.from(document.querySelectorAll(".filter-toggle"));

let nodes = [];
let links = [];
let selectedNodeId = null;
let tempId = -1;
let undoStack = [];
let recentDragAt = 0;
let recentDragNodeId = null;

const typeLabels = {
    device: "デバイス",
    license: "ライセンス",
    consumable: "消耗品",
};

function setStatus(message) {
    statusEl.textContent = message;
    if (!message) {
        return;
    }
    setTimeout(() => {
        statusEl.textContent = "";
    }, 3000);
}

function getActiveTypes() {
    return filterToggles
        .filter((toggle) => toggle.checked)
        .map((toggle) => toggle.value);
}

function isTypeVisible(nodeType) {
    const activeTypes = getActiveTypes();
    return activeTypes.includes(nodeType);
}

function getCsrfToken() {
    const meta = document.querySelector("meta[name='csrf-token']");
    return meta ? meta.getAttribute("content") : "";
}

function syncUndoButton() {
    undoButton.disabled = undoStack.length === 0;
}

function linkExists(source, target) {
    return links.some(
        (link) =>
            link.source_id === source.id &&
            link.source_type === source.type &&
            link.target_id === target.id &&
            link.target_type === target.type
    );
}

function createCard(node) {
    const card = document.createElement("div");
    card.className = "asset-card";
    card.dataset.id = node.id;
    card.dataset.type = node.type;
    card.style.left = `${node.x}px`;
    card.style.top = `${node.y}px`;

    const typeEl = document.createElement("div");
    typeEl.className = "asset-type";
    typeEl.textContent = typeLabels[node.type] || node.type;

    const nameEl = document.createElement("div");
    nameEl.className = "asset-name";
    nameEl.textContent = node.name;

    card.appendChild(typeEl);
    card.appendChild(nameEl);

    card.addEventListener("pointerdown", (event) => startDrag(event, card));
    card.addEventListener("click", () => handleSelect(card));
    card.addEventListener("dblclick", () => handleRename(node, nameEl));

    return card;
}

function handleRename(node, nameEl) {
    const nextName = window.prompt("名称を入力してください。", node.name);
    if (!nextName) {
        return;
    }
    node.name = nextName;
    nameEl.textContent = nextName;
}

function handleSelect(card) {
    const nodeId = Number(card.dataset.id);

    if (recentDragNodeId === nodeId && Date.now() - recentDragAt < 250) {
        return;
    }

    document.querySelectorAll(".asset-card").forEach((el) => {
        el.classList.remove("selected");
    });

    card.classList.add("selected");

    if (selectedNodeId === null) {
        selectedNodeId = nodeId;
        return;
    }

    if (selectedNodeId === nodeId) {
        selectedNodeId = null;
        card.classList.remove("selected");
        return;
    }

    const source = nodes.find((node) => node.id === selectedNodeId);
    const target = nodes.find((node) => node.id === nodeId);

    if (source && target) {
        if (linkExists(source, target)) {
            setStatus("同じ接続が既に存在します。");
            selectedNodeId = null;
            card.classList.remove("selected");
            return;
        }
        links.push({
            source_id: source.id,
            source_type: source.type,
            target_id: target.id,
            target_type: target.type,
        });
        if (plumb) {
            const sourceEl = getCardElement(source.id);
            const targetEl = getCardElement(target.id);
            if (sourceEl && targetEl) {
                plumb.connect({ source: sourceEl, target: targetEl });
            }
        }
        drawLinks();
        setStatus("接続を追加しました。");
    }

    selectedNodeId = null;
    card.classList.remove("selected");
}

function startDrag(event, card) {
    const nodeId = Number(card.dataset.id);
    const node = nodes.find((item) => item.id === nodeId);
    if (!node) {
        return;
    }

    const startX = event.clientX;
    const startY = event.clientY;
    const originX = node.x;
    const originY = node.y;
    let moved = false;
    const threshold = 4;

    function onMove(moveEvent) {
        const deltaX = moveEvent.clientX - startX;
        const deltaY = moveEvent.clientY - startY;
        if (!moved && Math.hypot(deltaX, deltaY) < threshold) {
            return;
        }
        moved = true;
        node.x = originX + deltaX;
        node.y = originY + deltaY;
        card.style.left = `${node.x}px`;
        card.style.top = `${node.y}px`;
        drawLinks();
    }

    function onUp() {
        window.removeEventListener("pointermove", onMove);
        window.removeEventListener("pointerup", onUp);
        if (moved) {
            recentDragAt = Date.now();
            recentDragNodeId = nodeId;
        }
    }

    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
}

function drawLinks() {
    while (linesLayer.firstChild) {
        linesLayer.removeChild(linesLayer.firstChild);
    }

    const defs = createArrowMarker();
    linesLayer.appendChild(defs);

    links.forEach((link, index) => {
        const source = nodes.find((node) => node.id === link.source_id);
        const target = nodes.find((node) => node.id === link.target_id);
        if (!source || !target) {
            return;
        }
        if (!isTypeVisible(source.type) || !isTypeVisible(target.type)) {
            return;
        }

        const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
        line.setAttribute("x1", source.x + 90);
        line.setAttribute("y1", source.y + 36);
        line.setAttribute("x2", target.x + 90);
        line.setAttribute("y2", target.y + 36);
        line.setAttribute("stroke", "#2d6cdf");
        line.setAttribute("stroke-width", "2");
        line.setAttribute("opacity", "0.8");
        line.setAttribute("marker-end", "url(#arrow-head)");
        line.dataset.index = String(index);
        line.addEventListener("click", () => removeLink(index));
        linesLayer.appendChild(line);
    });
}

function createArrowMarker() {
    const defs = document.createElementNS("http://www.w3.org/2000/svg", "defs");
    const marker = document.createElementNS("http://www.w3.org/2000/svg", "marker");
    marker.setAttribute("id", "arrow-head");
    marker.setAttribute("viewBox", "0 0 10 10");
    marker.setAttribute("refX", "8");
    marker.setAttribute("refY", "5");
    marker.setAttribute("markerWidth", "8");
    marker.setAttribute("markerHeight", "8");
    marker.setAttribute("orient", "auto-start-reverse");

    const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    path.setAttribute("d", "M 0 0 L 10 5 L 0 10 z");
    path.setAttribute("fill", "#2d6cdf");

    marker.appendChild(path);
    defs.appendChild(marker);
    return defs;
}

function removeLink(index) {
    const ok = window.confirm("接続を削除しますか？");
    if (!ok) {
        return;
    }
    const removed = links.splice(index, 1)[0];
    if (removed) {
        undoStack.push(removed);
        syncUndoButton();
    }
    drawLinks();
    setStatus("接続を削除しました。");
}

function undoLastRemoval() {
    if (undoStack.length === 0) {
        return;
    }
    const link = undoStack.pop();
    const source = nodes.find((node) => node.id === link.source_id);
    const target = nodes.find((node) => node.id === link.target_id);
    if (!source || !target) {
        syncUndoButton();
        setStatus("削除した接続の元カードが見つかりません。");
        return;
    }
    if (linkExists(source, target)) {
        syncUndoButton();
        setStatus("同じ接続が既に存在します。");
        return;
    }
    links.push(link);
    drawLinks();
    syncUndoButton();
    setStatus("接続の削除を取り消しました。");
}

function getCardElement(nodeId) {
    return document.querySelector(`.asset-card[data-id='${nodeId}']`);
}

function renderGraph() {
    document.querySelectorAll(".asset-card").forEach((node) => node.remove());

    nodes.filter((node) => isTypeVisible(node.type)).forEach((node) => {
        const card = createCard(node);
        canvas.appendChild(card);
    });

    drawLinks();
    if (plumb) {
        links.forEach((link) => {
            const sourceEl = getCardElement(link.source_id);
            const targetEl = getCardElement(link.target_id);
            if (sourceEl && targetEl) {
                plumb.connect({ source: sourceEl, target: targetEl });
            }
        });
    }
}

function handleFilterChange() {
    selectedNodeId = null;
    renderGraph();
}

function addNode() {
    const type = typeSelect.value;
    const name = nameInput.value.trim();
    if (!name) {
        setStatus("名称を入力してください。");
        return;
    }

    nodes.push({
        id: tempId,
        type,
        name,
        x: 40 + (nodes.length * 40),
        y: 80 + (nodes.length * 20),
    });
    tempId -= 1;
    nameInput.value = "";
    renderGraph();
}

async function loadGraph() {
    const response = await fetch(loadUrl);
    const data = await response.json();
    nodes = data.nodes || [];
    links = data.links || [];
    selectedNodeId = null;
    undoStack = [];
    syncUndoButton();
    renderGraph();
}

async function saveGraph() {
    const payload = {
        nodes,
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
        const data = await response.json();
        setStatus("保存に失敗しました。");
        return;
    }

    setStatus("保存しました。");
    await loadGraph();
}

addButton.addEventListener("click", addNode);
saveButton.addEventListener("click", saveGraph);
reloadButton.addEventListener("click", loadGraph);
undoButton.addEventListener("click", undoLastRemoval);
filterToggles.forEach((toggle) => {
    toggle.addEventListener("change", handleFilterChange);
});

loadGraph();
