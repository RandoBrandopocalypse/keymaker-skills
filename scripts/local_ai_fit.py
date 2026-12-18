#!/usr/bin/env python3
"""Local-AI runtime & hardware tier recommender (desktop/laptop + offline phone).
Zero external dependencies. Given device class, RAM, VRAM, storage, and NVMe tier,
recommends the practical local inference stack and context ceiling without guessing cloud pricing.
"""
import argparse
import json
import sys


def recommend(
    ram_gb: float,
    vram_gb: float,
    unified: bool,
    nvme_gen: int,
    device_class: str = "desktop",
    free_storage_gb: float = 20.0,
) -> dict:
    if device_class == "phone":
        usable_ram = round(ram_gb * 0.55, 2)
        storage_ok = free_storage_gb >= 4.0
        if ram_gb < 6:
            tier = "phone-micro-offline"
            runtime = "PocketPal AI / llama.cpp mobile (0.5B-1.5B Q4_K_M)"
            max_ctx = 2048
            notes = (
                "Under 6 GB phone RAM: stick to 0.5B-1.5B Q4_K_M (~0.6-1.1 GB weights) for emergency airplane-mode Q&A. "
                "Close background apps to avoid OS OOM kills."
            )
        elif ram_gb < 12:
            tier = "phone-standard-offline"
            runtime = "PocketPal AI / Locally AI / MLC Chat (1.7B-3B Q4_K_M)"
            max_ctx = 4096
            notes = (
                "6-10 GB phone RAM: fits 1.7B-3B Q4_K_M (~1.2-2.2 GB weights) cleanly offline. "
                "Keep sessions short on battery; pair with a power bank for multi-hour outages."
            )
        else:
            tier = "phone-flagship-offline"
            runtime = "PocketPal AI / Locally AI / MLC Chat (3B-4B Q4_K_M)"
            max_ctx = 8192
            notes = (
                "12 GB+ phone RAM: fits 3B-4B Q4_K_M (including offline medical/reference models) with thermal throttling headroom."
            )
        if not storage_ok:
            notes += " STORAGE WARNING: <4 GB free storage; clear space before downloading offline GGUF weights."
        return {
            "hardware": {
                "device_class": "phone",
                "ram_gb": ram_gb,
                "estimated_usable_ram_gb": usable_ram,
                "free_storage_gb": free_storage_gb,
                "storage_headroom_ok": storage_ok,
            },
            "tier": tier,
            "recommended_runtime": runtime,
            "moe_ssd_streaming_viable": False,
            "safe_context_ceiling": max_ctx,
            "notes": notes,
        }

    effective_mem = ram_gb if unified else max(ram_gb, vram_gb)

    if effective_mem < 12:
        tier = "edge-cpu-stopgap"
        runtime = "llama.cpp or Ollama (small dense 1.5B-3B Q4_K_M)"
        max_ctx = 4096 if effective_mem <= 8 else 8192
        moe_streaming = False
        notes = (
            "Under 12 GB memory: keep single-slot small dense models (1.7B-3B Q4_K_M, ~2.2-2.5 GiB RSS at 8K ctx). "
            "Avoid stacking multiple local runtimes or MoE SSD streaming."
        )
    elif (unified and ram_gb >= 24) or (vram_gb >= 12 and ram_gb >= 32):
        tier = "moe-streaming-ready"
        runtime = "Magnitude (Apache-2.0 MoE expert streaming) + Ollama/llama.cpp fallback"
        max_ctx = 65536 if effective_mem >= 48 else 32768
        moe_streaming = True
        ssd_note = "PCIe 4.0/5.0 NVMe ideal for expert prefetch." if nvme_gen >= 4 else "Upgrade to PCIe 4.0+ NVMe for faster disk-spill decode."
        notes = (
            f"Meets active-expert VRAM/unified floor for sparse MoE streaming across VRAM -> RAM -> NVMe SSD (read-only). {ssd_note}"
        )
    else:
        tier = "midrange-local"
        runtime = "Ollama / llama.cpp (7B-14B Q4_K_M) or Magnitude (small MoE)"
        max_ctx = 16384
        moe_streaming = ram_gb >= 16 and (vram_gb >= 8 or unified)
        notes = (
            "16 GB+ class: fits 7B-14B dense models cleanly; can trial Magnitude MoE streaming on smaller sparse models."
        )

    return {
        "hardware": {
            "device_class": "desktop",
            "ram_gb": ram_gb,
            "vram_gb": vram_gb,
            "unified_memory": unified,
            "nvme_pcie_gen": nvme_gen,
        },
        "tier": tier,
        "recommended_runtime": runtime,
        "moe_ssd_streaming_viable": moe_streaming,
        "safe_context_ceiling": max_ctx,
        "notes": notes,
    }


def main() -> int:
    p = argparse.ArgumentParser(description="Recommend local-AI inference runtime for desktop or offline phone hardware")
    p.add_argument("--device-class", choices=["desktop", "phone"], default="desktop", help="Target device class")
    p.add_argument("--ram-gb", type=float, default=16.0)
    p.add_argument("--vram-gb", type=float, default=0.0)
    p.add_argument("--free-storage-gb", type=float, default=20.0, help="Free local storage in GB (checked for phone offline weights)")
    p.add_argument("--unified", action="store_true", help="Unified memory architecture (e.g. Apple Silicon / Strix Halo)")
    p.add_argument("--nvme-gen", type=int, default=4, choices=[3, 4, 5])
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()

    if args.self_test:
        r1 = recommend(8.0, 0.0, False, 3)
        r2 = recommend(48.0, 48.0, True, 4)
        r3 = recommend(8.0, 0.0, True, 4, device_class="phone", free_storage_gb=12.0)
        r4 = recommend(4.0, 0.0, True, 4, device_class="phone", free_storage_gb=2.0)
        assert r1["tier"] == "edge-cpu-stopgap" and not r1["moe_ssd_streaming_viable"]
        assert r2["tier"] == "moe-streaming-ready" and r2["moe_ssd_streaming_viable"]
        assert r3["tier"] == "phone-standard-offline" and r3["hardware"]["storage_headroom_ok"] is True
        assert r4["tier"] == "phone-micro-offline" and r4["hardware"]["storage_headroom_ok"] is False
        print(json.dumps({"status": "ok", "mode": "self-test", "tiers_checked": [r1["tier"], r2["tier"], r3["tier"], r4["tier"]]}))
        return 0

    print(
        json.dumps(
            recommend(
                args.ram_gb,
                args.vram_gb,
                args.unified,
                args.nvme_gen,
                device_class=args.device_class,
                free_storage_gb=args.free_storage_gb,
            ),
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
