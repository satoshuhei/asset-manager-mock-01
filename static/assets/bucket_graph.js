const bucketCanvas = document.getElementById("bucket-canvas");
const bucketSaveButton = document.getElementById("bucket-save");
const bucketReloadButton = document.getElementById("bucket-reload");
const bucketStatus = document.getElementById("bucket-status");

const loadUrl = bucketCanvas.dataset.loadUrl;
const saveUrl = bucketCanvas.dataset.saveUrl;

let nodes = [];
let buckets = [];
let links = [];

const BLOCK_WIDTH = 180;
const BLOCK_HEIGHT = 44;
const SNAP_THRESHOLD = 120;

function setStatus(message) {
    bucketStatus.textContent = message;
    if (!message) {
        return;
    }
    setTimeout(() => {
        bucketStatus.textContent = "";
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
    buckets = buckets.map((bucket) => ({
        ...bucket,
        accepts: (bucket.accepts || []).map((item) => normalizeType(item)),
    }));
}

function render() {
    while (bucketCanvas.firstChild) {
        bucketCanvas.removeChild(bucketCanvas.firstChild);
    }

    buckets.forEach((bucket) => {
        const bucketEl = document.createElement("div");
        bucketEl.className = "bucket-slot";
        bucketEl.dataset.id = bucket.id;
        bucketEl.dataset.accepts = bucket.accepts.join(",");
        bucketEl.style.left = `${bucket.x}px`;
        bucketEl.style.top = `${bucket.y}px`;
        bucketEl.style.width = `${bucket.w}px`;
        bucketEl.style.height = `${bucket.h}px`;
        bucketCanvas.appendChild(bucketEl);
    });

    nodes.forEach((node) => {
        const block = document.createElement("div");
        block.className = `bucket-block ${node.type}`;
        block.dataset.id = node.id;
        block.dataset.type = node.type;
        block.textContent = node.name;
        block.style.left = `${node.x}px`;
        block.style.top = `${node.y}px`;

        if (node.type !== "device") {
            block.addEventListener("pointerdown", (event) => startDrag(event, block));
        }

        bucketCanvas.appendChild(block);
    });

    applySnappedPositions();
}

function applySnappedPositions() {
    links.forEach((link) => {
        const bucket = buckets.find((item) => item.id === link.bucket_id);
        const node = nodes.find((item) => item.id === link.node_id);
        if (!bucket || !node) {
            return;
        }
        const block = findBlockElement(node.id);
        if (!block) {
            return;
        }
        const { left, top } = getSnapPosition(bucket);
        block.style.left = `${left}px`;
        block.style.top = `${top}px`;
        node.x = left;
        node.y = top;
    });
}

function findBlockElement(nodeId) {
    return bucketCanvas.querySelector(`.bucket-block[data-id='${nodeId}']`);
}

function startDrag(event, block) {
    event.preventDefault();
    const nodeId = Number(block.dataset.id);
    const node = nodes.find((item) => item.id === nodeId);
    if (!node) {
        return;
    }

    const canvasRect = bucketCanvas.getBoundingClientRect();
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
        highlightBucket(node);
    }

    function onUp() {
        window.removeEventListener("pointermove", onMove);
        window.removeEventListener("pointerup", onUp);
        handleDrop(node, block);
        clearBucketHighlights();
    }

    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
}

function highlightBucket(node) {
    const target = findNearestBucket(node, (bucket) =>
        bucket.accepts.includes(node.type)
    ).bucket;
    const nearest = findNearestBucket(node, () => true).bucket;
    bucketCanvas.querySelectorAll(".bucket-slot").forEach((bucketEl) => {
        bucketEl.classList.remove("snap-ready");
        bucketEl.classList.remove("invalid");
    });

    if (!target) {
        if (!nearest) {
            return;
        }
        const nearestEl = bucketCanvas.querySelector(
            `.bucket-slot[data-id='${nearest.id}']`
        );
        if (nearestEl) {
            nearestEl.classList.add("invalid");
        }
        return;
    }

    const bucketEl = bucketCanvas.querySelector(`.bucket-slot[data-id='${target.id}']`);
    if (!bucketEl) {
        return;
    }

    bucketEl.classList.add("snap-ready");
}

function clearBucketHighlights() {
    bucketCanvas.querySelectorAll(".bucket-slot").forEach((bucketEl) => {
        bucketEl.classList.remove("snap-ready");
        bucketEl.classList.remove("invalid");
    });
}

function findNearestBucket(node, filterFn) {
    let closest = null;
    let closestDist = Number.MAX_SAFE_INTEGER;

    buckets.forEach((bucket) => {
        if (filterFn && !filterFn(bucket)) {
            return;
        }
        const bucketCenterX = bucket.x + bucket.w / 2;
        const bucketCenterY = bucket.y + bucket.h / 2;
        const nodeCenterX = node.x + BLOCK_WIDTH / 2;
        const nodeCenterY = node.y + BLOCK_HEIGHT / 2;
        const dist = Math.hypot(bucketCenterX - nodeCenterX, bucketCenterY - nodeCenterY);
        if (dist < SNAP_THRESHOLD && dist < closestDist) {
            closest = bucket;
            closestDist = dist;
        }
    });

    return { bucket: closest, dist: closestDist };
}

function getSnapPosition(bucket) {
    return {
        left: Math.round(bucket.x + bucket.w / 2 - BLOCK_WIDTH / 2),
        top: Math.round(bucket.y + bucket.h / 2 - BLOCK_HEIGHT / 2),
    };
}

function handleDrop(node, block) {
    const accepting = findNearestBucket(node, (bucket) =>
        bucket.accepts.includes(node.type)
    );
    const nearest = findNearestBucket(node, () => true);

    if (!accepting.bucket) {
        if (nearest.bucket) {
            setStatus("型が合わないため吸着できません。");
        }
        removeLink(node.id);
        return;
    }

    const bucket = accepting.bucket;

    const isTaken = links.some((link) => link.bucket_id === bucket.id && link.node_id !== node.id);
    if (isTaken) {
        setStatus("そのバケットは使用中です。");
        return;
    }

    const snap = getSnapPosition(bucket);
    block.style.left = `${snap.left}px`;
    block.style.top = `${snap.top}px`;
    node.x = snap.left;
    node.y = snap.top;

    links = links.filter((link) => link.node_id !== node.id);
    links.push({ bucket_id: bucket.id, node_id: node.id });
}

function removeLink(nodeId) {
    links = links.filter((link) => link.node_id !== nodeId);
}

async function loadGraph() {
    const response = await fetch(loadUrl);
    const data = await response.json();
    nodes = data.nodes || [];
    buckets = data.buckets || [];
    links = data.links || [];
    normalizeData();
    render();
}

async function saveGraph() {
    const payload = {
        nodes,
        buckets,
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

bucketSaveButton.addEventListener("click", saveGraph);
bucketReloadButton.addEventListener("click", loadGraph);

loadGraph();
