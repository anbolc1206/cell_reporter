# 教會小組回報系統（Django）

## 快速啟動
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py loaddata cellreport/fixtures.json

# 建立超級使用者（牧者）
python manage.py createsuperuser  # 輸入帳密

# 啟動
python manage.py runserver
```

開啟 http://127.0.0.1:8000
- 一般同工：請在「/admin」建立一般帳號並加入 `worker` 群組（可填寫，無法看清單）。
- 牧者：超級使用者或加入 `pastor` 群組的使用者可在「回報清單」與 `/admin` 檢視與維護。

## 權限設計
- 牧者（superuser 或 `pastor` 群組）：可檢視回報清單與進入 /admin 作維護。
- 同工（`worker` 群組）：可填寫回報單，不可瀏覽回報清單。

## 表單流程
- Section1：選小組，自動帶入小組長（兒主不強制），日期限定最近或上一次聚會日。
- Section2：預覽組員並逐一回報三類出席（主日、小組、RPG）。可跳至名單維護增刪改。
- Section3：小組長自述四面向；若選擇 2 或 3，顯示說明欄。
- Section4：先輸入新人數，再產生相對應的新人表格。
- Section5：小組回報簡述。
- Section6：同工會事項；提交後一次存檔。

## 兒主特例
在「小組」將 `is_children_ministry` 打勾即可。此時 Section1 不強制小組長姓名。

## 後續建議
- 匯出 Excel 或 PDF 報表。
- 帳號整合（Google/Microsoft 登入）。
- 使用 HTMX 優化互動。
- 加入審核流程與回填機制。

## v2 新功能
- 手機號碼＋四位數密碼登入；登入後只見自己小組（支援一人多組）。
- 管理後台 `/manager/dashboard`：小組管理、名單維護入口、指派小組長。
- 匯出 Excel：首頁按鈕或 `/export/xlsx/`（牧者限定）。
- 出席選項改大按鈕式（Radio）。
- 每一步驟顯示進度條。

### 權限群組
請在 /admin → 群組 建立：
- `pastor`：牧者，可看回報清單與匯出。
- `manager`：管理後台。
- `worker`：小組長，只能填表。

### 指派小組長到小組
到 `/manager/assign` 選擇使用者與小組新增對應。
登入後小組長首頁會看到「我的小組」按鈕清單。

## v5 更新
- Section3：四大面向只有第三項顯示簡述欄。
- 牧者端：移除 Excel 入口，新增「查看所有回報」卡片式清單（手機友善）。
- 匯出 Excel 僅限 manager 使用。
- 新增 deploy/README_deploy.md（PythonAnywhere 與 Docker 部署）。
- 新增 docs/ui_mockup_pastor.html（牧者端 UI 示意）。
- 新增 docs/user_guide_for_leaders.md（50–70 歲小組長簡易指南）。
