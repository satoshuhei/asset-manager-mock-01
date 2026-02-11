import React, { useMemo, useState } from "react";
import { createRoot } from "react-dom/client";

const rootEl = document.getElementById("config-editor-root");
const saveButton = document.getElementById("config-editor-save");
const statusLabel = document.getElementById("config-editor-status");
const dataScript = document.getElementById("config-editor-data");

if (!rootEl || !dataScript) {
    throw new Error("構成編集の初期化に失敗しました。");
}

const loadUrl = rootEl.dataset.loadUrl;
const saveUrl = rootEl.dataset.saveUrl;

const initialData = JSON.parse(dataScript.textContent || "{}");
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

function getCsrfToken() {
    const meta = document.querySelector("meta[name='csrf-token']");
    return meta ? meta.getAttribute("content") : "";
}

function normalizeErrors(payload) {
    if (!payload || !payload.errors) {
        return ["保存に失敗しました。"];
    }
    const errors = payload.errors;
    const messages = [];
    Object.keys(errors).forEach((key) => {
        const value = errors[key];
        if (Array.isArray(value)) {
            value.forEach((msg) => messages.push(msg));
            return;
        }
        messages.push(String(value));
    });
    return messages.length ? messages : ["保存に失敗しました。"];
}

function App() {
    const [assets] = useState(initialData.assets || {});
    const [slots, setSlots] = useState(initialData.slots || []);
    const [errors, setErrors] = useState([]);
    const [saving, setSaving] = useState(false);

    const allAssigned = useMemo(() => {
        const assigned = new Set();
        slots.forEach((slot) => {
            slot.items.forEach((itemId) => assigned.add(`${slot.type}:${itemId}`));
        });
        return assigned;
    }, [slots]);

    function updateSlot(slotType, items) {
        setSlots(
            slots.map((slot) => {
                if (slot.type !== slotType) {
                    return slot;
                }
                return { ...slot, items };
            })
        );
    }

    function addItem(slotType, itemId) {
        if (allAssigned.has(`${slotType}:${itemId}`)) {
            return;
        }
        const slot = slots.find((item) => item.type === slotType);
        if (!slot) {
            return;
        }
        updateSlot(slotType, slot.items.concat([itemId]));
    }

    function removeItem(slotType, index) {
        const slot = slots.find((item) => item.type === slotType);
        if (!slot) {
            return;
        }
        const nextItems = slot.items.slice();
        nextItems.splice(index, 1);
        updateSlot(slotType, nextItems);
    }

    function moveItem(slotType, index, direction) {
        const slot = slots.find((item) => item.type === slotType);
        if (!slot) {
            return;
        }
        const nextItems = slot.items.slice();
        const targetIndex = index + direction;
        if (targetIndex < 0 || targetIndex >= nextItems.length) {
            return;
        }
        const temp = nextItems[index];
        nextItems[index] = nextItems[targetIndex];
        nextItems[targetIndex] = temp;
        updateSlot(slotType, nextItems);
    }

    async function save() {
        setSaving(true);
        setErrors([]);
        const payload = { slots };
        const response = await fetch(saveUrl, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": getCsrfToken(),
            },
            body: JSON.stringify(payload),
        });

        if (!response.ok) {
            const data = await response.json().catch(() => ({}));
            setErrors(normalizeErrors(data));
            setStatus("保存に失敗しました。");
            setSaving(false);
            return;
        }

        setStatus("保存しました。");
        setSaving(false);
    }

    window.configEditorSave = save;

    function renderPaletteSection(typeKey) {
        const items = assets[typeKey] || [];
        const slotType = `${typeKey}_slot`;
        const label = SLOT_LABELS[slotType] || typeKey;

        return (
            <div className="config-editor-section">
                <div className="config-editor-section-title">{label}</div>
                <div className="config-editor-list">
                    {items.map((item) => {
                        const key = `${slotType}:${item.id}`;
                        const disabled = allAssigned.has(key);
                        return (
                            <div className="config-editor-item" key={key}>
                                <strong>{item.name}</strong>
                                <div className="config-editor-item-actions">
                                    <button
                                        className="config-editor-mini-button primary"
                                        type="button"
                                        disabled={disabled}
                                        onClick={() => addItem(slotType, item.id)}
                                    >
                                        追加
                                    </button>
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>
        );
    }

    function renderSlot(slotType) {
        const slot = slots.find((item) => item.type === slotType) || {
            type: slotType,
            items: [],
        };
        const label = SLOT_LABELS[slotType] || slotType;
        const assetType = slotType.replace("_slot", "");
        const items = slot.items.map((itemId) => {
            const asset = (assets[assetType] || []).find((item) => item.id === itemId);
            return {
                id: itemId,
                name: asset ? asset.name : `ID:${itemId}`,
            };
        });

        return (
            <div className="config-editor-section">
                <div className="config-editor-slot">
                    <div className="config-editor-slot-title">{label} スロット</div>
                    <div className="config-editor-list">
                        {items.map((item, index) => (
                            <div
                                className="config-editor-item"
                                key={`${slotType}:${item.id}`}
                            >
                                <strong>{item.name}</strong>
                                <div className="config-editor-item-actions">
                                    <button
                                        className="config-editor-mini-button"
                                        type="button"
                                        onClick={() => moveItem(slotType, index, -1)}
                                    >
                                        ↑
                                    </button>
                                    <button
                                        className="config-editor-mini-button"
                                        type="button"
                                        onClick={() => moveItem(slotType, index, 1)}
                                    >
                                        ↓
                                    </button>
                                    <button
                                        className="config-editor-mini-button danger"
                                        type="button"
                                        onClick={() => removeItem(slotType, index)}
                                    >
                                        削除
                                    </button>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="config-editor-layout">
            <div className="config-editor-panel">
                <div className="config-editor-panel-title">パレット</div>
                {renderPaletteSection("device")}
                {renderPaletteSection("license")}
                {renderPaletteSection("consumable")}
            </div>
            <div className="config-editor-panel">
                <div className="config-editor-panel-title">スロット</div>
                {renderSlot("device_slot")}
                {renderSlot("license_slot")}
                {renderSlot("consumable_slot")}
                {errors.length ? (
                    <div className="config-editor-error">
                        {errors.map((message, index) => (
                            <div key={index}>{message}</div>
                        ))}
                    </div>
                ) : null}
                {saving ? (
                    <div className="config-editor-error">保存中...</div>
                ) : null}
            </div>
        </div>
    );
}

function mount() {
    const root = createRoot(rootEl);
    root.render(<App />);
}

if (saveButton) {
    saveButton.addEventListener("click", () => {
        if (window.configEditorSave) {
            window.configEditorSave();
        }
    });
}

mount();
