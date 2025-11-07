# 部署指南（PythonAnywhere 或自家伺服器）

## 一、PythonAnywhere（推薦給教會）
1. 建 venv 並安裝套件
```
mkvirtualenv cellreport --python=python3.10
pip install -r /home/youruser/cell_reporter_v5/requirements.txt
```
2. 建資料庫
```
cd /home/youruser/cell_reporter_v5
python manage.py migrate
python manage.py loaddata cellreport/fixtures.json
python manage.py loaddata cellreport/fixtures_groups.json || true
python manage.py loaddata cellreport/fixtures_weekdays.json || true
python manage.py createsuperuser
```
3. 在 PythonAnywhere「Web」頁籤：
- Source code 指到 `cell_reporter_v5`
- WSGI 設定指向 `config.wsgi:application`
- Virtualenv 填 `~/.virtualenvs/cellreport`
- Reload 網站

4. 設定環境變數（可選）
- `DEBUG=False`（改在 `config/settings.py`）
- `ALLOWED_HOSTS` 加入你的網域

## 二、Docker（自家伺服器）
```
docker build -t church-cellreport:latest .
docker run -d -p 8000:8000 --name cellreport church-cellreport:latest
```
初次啟動後進容器執行 migrate 與 createsuperuser 即可。

## 三、管理步驟建議
- 先在 /admin 建立群組：pastor、manager、worker
- 幫小組長建立帳號（帳號=手機號碼，密碼=四位數）並加入 worker
- /manager/assign 指派帳號 ↔ 小組
- 牧者加入 pastor 群組即可查看所有回報
