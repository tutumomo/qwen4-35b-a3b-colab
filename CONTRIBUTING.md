# 貢獻指南（Contributing）

歡迎提交 Issue 或 Pull Request 改善本專案對 `Qwen4-35B-A3B` 在 Google Colab 上各類 GPU 環境的支援！

## 提交 PR 前請確認

1. **清除輸出結果**：提交 `.ipynb` 變更前，請先清除儲存格的執行輸出（`outputs: []`、`execution_count: null`），避免將敏感資訊（如 `HF_TOKEN`、`API_KEY` 或公開 Tunnel URL）誤提交至版本庫。
2. **通過本地驗證**：
   ```bash
   python scripts/validate_notebook.py
   ```
3. **標註測試環境**：PR 說明中請附註實際測試過的 Colab GPU 類型（如 T4 / L4 / A100 / H100）與所使用的推論引擎（`llama.cpp` 或 `vLLM`）。
