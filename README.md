# askSkiss · 个人月历 (Personal Calendar 2027)

- `app/` — Python 生成服务（FastAPI）。`build.py` 由生辰生成中英两版 15 页 PDF；`server.py` 提供 API。
- `web/` — 静态前端（calendar.askskiss.com，部署在 Netlify）。
- `Dockerfile` / `render.yaml` — Render 部署（Docker，含 Chromium 与 Noto CJK / Inter 字体）。

本地试跑：
```
cd app && pip install -r requirements.txt
CHROME=google-chrome uvicorn server:app --port 8765
cd ../web && python3 -m http.server 8080   # 打开 http://localhost:8080
```
命令行：`python3 app/build.py /tmp/job 1980-11-22 18:00 M 名字`
