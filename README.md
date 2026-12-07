# Qwen4-35B-A3B Google Colab 推論服務

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/tutumomo/qwen4-35b-a3b-colab/blob/main/Qwen4_35B_A3B_Inference_Colab.ipynb)
[![Validate Notebook](https://github.com/tutumomo/qwen4-35b-a3b-colab/actions/workflows/validate-notebook.yml/badge.svg)](https://github.com/tutumomo/qwen4-35b-a3b-colab/actions/workflows/validate-notebook.yml)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

在 **Google Colab** 上一鍵載入並啟動阿里巴巴開源多模態 MoE 模型 **Qwen4-35B-A3B** 的 **OpenAI 相容推論 API 服務**，支援串流回覆、Thinking 思考模式、Tool Calling、圖像多模態理解與免帳號公開 HTTPS 網址（Cloudflare Tunnel）。

---

## 快速開始（一鍵開啟 Colab）

1. 點擊上方 **Open In Colab** 按鈕，直接於 Google Colab 載入 `Qwen4_35B_A3B_Inference_Colab.ipynb`。
2. 至 Colab 上方選單點選 **執行階段 → 變更執行階段類型 → GPU**（推薦 **L4 / A100 / H100**；免費版 **T4** 亦可輕量體驗）。
3. 由上往下依序執行 **Step 1 ～ Step 5**，即可取得本機與公開 HTTPS 的 OpenAI 相容端點（`https://xxxx.trycloudflare.com/v1`）。
4. 執行 **Step 6 ～ Step 7** 驗證 Thinking 思考鏈、Non-Thinking 快速模式、Tool Calling 與多模態圖像理解。

---

## GPU 規格與自動調配策略

`Qwen4-35B-A3B` 採用 35B MoE 主幹（每 Token 僅激活 3B）＋約 20B Per-Layer N-gram 嵌入表（Engram）＋ 2B MTP 投機解碼頭。本 Notebook 會依據偵測到的 GPU、VRAM 與 Compute Capability 自動套用最佳配置：

| Colab GPU | VRAM | 系統 RAM | 自動選用引擎 | 預設模型 / 量化 | 預設 Context | 記憶體與加速策略 |
| :--- | :---: | :---: | :---: | :--- | :---: | :--- |
| **H100 80GB** | 80 GB | ~167 GB | **`vLLM`** | `Qwen/Qwen4-35B-A3B-FP8` | 131,072 | 原生 FP8 Tensor Core + FP8 KV Cache + MTP |
| **A100 80GB** | 80 GB | ~167 GB | **`llama.cpp`** *(可改 vLLM)* | `unsloth/Qwen4-35B-A3B-GGUF:UD-Q6_K_XL` | 131,072 | 全 MoE 進 VRAM + Engram 放 RAM/mmap |
| **A100 40GB** | 40 GB | ~83 GB | **`llama.cpp`** | `unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL` | 65,536 | 全 MoE 進 VRAM + Engram 放 RAM/mmap |
| **L4 24GB** | 22.5 GB | ~53 GB | **`llama.cpp`** | `unsloth/Qwen4-35B-A3B-GGUF:UD-IQ4_XS` | 32,768 | Engram 放 CPU + 16 層 MoE Offload + 2GB LRU Cache |
| **T4 16GB** | 15 GB | ~12.7 GB | **`llama.cpp`** | `unsloth/Qwen4-35B-A3B-GGUF:UD-IQ2_XXS` | 8,192 | Engram lazy mmap + 28 層 MoE Offload（體驗用） |

---

## API 呼叫範例（OpenAI Python SDK）

啟動 Step 5 取得公開端點後，可直接串接 Open WebUI、Chatbox、Cursor、Cline 或任何 OpenAI 相容客戶端：

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://<your-tunnel>.trycloudflare.com/v1",
    api_key="EMPTY",  # 若在 Step 2 有設定 API_KEY，請改為你的金鑰
)

# Thinking 模式（官方建議參數）
resp = client.chat.completions.create(
    model="Qwen4-35B-A3B",
    messages=[{"role": "user", "content": "請用繁體中文介紹 Qwen4-35B-A3B 的混合注意力架構。"}],
    temperature=1.0,
    top_p=0.95,
    extra_body={"top_k": 20, "min_p": 0.0},
)
print(resp.choices[0].message.content)

# Non-Thinking 快速模式（關閉思考鏈）
fast_resp = client.chat.completions.create(
    model="Qwen4-35B-A3B",
    messages=[{"role": "user", "content": "用三點條列介紹台北必訪景點。"}],
    temperature=0.7,
    top_p=0.80,
    presence_penalty=1.5,
    extra_body={"top_k": 20, "min_p": 0.0, "chat_template_kwargs": {"enable_thinking": False}},
)
print(fast_resp.choices[0].message.content)
```

---

## 專案結構

```text
qwen4-35b-a3b-colab/
├── Qwen4_35B_A3B_Inference_Colab.ipynb  # 主程式：8 步驟一鍵部署 Colab Notebook
├── scripts/
│   └── validate_notebook.py             # Notebook JSON 結構與 Python 語法驗證腳本
├── .github/
│   ├── workflows/
│   │   └── validate-notebook.yml        # GitHub Actions 自動驗證 CI
│   └── ISSUE_TEMPLATE/
│       ├── bug_report.yml               # 問題回報表單
│       └── config.yml
├── CONTRIBUTING.md                      # 貢獻指南
├── LICENSE                              # Apache License 2.0
├── .gitignore
├── .gitattributes
└── README.md
```

---

## 實用提示與常見排錯

- **Google Drive 冷備份（雙層同步，避免重複下載）**：於 Step 2 勾選 `CACHE_TO_GDRIVE = True`（可自訂 `GDRIVE_CACHE_DIR`）。Notebook 會採用 **Google Drive ↔ 本機 NVMe SSD 雙層同步**（先還原至 `/content/qwen4_cache` 再執行 `mmap` 推論，首次下載完再自動備份回 Drive），避免直接在 Drive FUSE 上 `mmap` 造成卡頓或 symlink 錯誤（需 Google Drive 剩餘至少 40～70 GB 空間；空間不足時會自動略過備份）。
- **提升 Hugging Face 下載速度**：於 Colab 左側 **Secrets（鑰匙圖示）** 新增 `HF_TOKEN`，並於 Step 2 勾選 `USE_HF_TOKEN_SECRET = True`。
- **公開端點保護**：開啟 Cloudflare Tunnel 時，建議在 Step 2 填入自訂 `API_KEY`。
- **遇到 OOM（記憶體不足）**：回到 Step 2 調降 `GGUF_QUANT`（例如改為 `UD-IQ3_XXS` / `UD-IQ2_XXS`）、縮減 `CTX_SIZE`，或停用 `ENABLE_VISION`（節省 ~0.8 GB VRAM）。

## 授權條款

本專案採用 [Apache License 2.0](LICENSE) 授權。模型權重授權請參閱 [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) 與 [unsloth/Qwen4-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF)。
