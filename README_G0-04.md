# ERP Discuss Student - Moi truong dev (G0-04)

## Chay lan dau
1. Cai Docker Desktop (bat WSL2), mo len cho den khi Engine running.
2. Clone OCA queue (thu muc nay khong nam tren GitHub cua nhom):
   git clone --depth 1 --branch 19.0 https://github.com/OCA/queue.git third_party/queue
3. Copy config/odoo.conf.example thanh config/odoo.conf, doi admin_passwd.
4. docker compose up -d --build
5. Mo http://localhost:8069, tao database, kich hoat app "ERP Discuss Student".

## Kiem tra cai sach
docker compose run --rm odoo odoo -d odoo_discuss_test -i queue_job,erp_discuss_student --stop-after-init

## Dung / xoa
- Dung: docker compose down
- Xoa sach du lieu: docker compose down -v

## Quy trinh git
- Lam tren fork, nhanh feature/<ten-task>.
- Chi Leader push/merge vao repo goc.
- Khong commit mat khau, .env, config/odoo.conf, dataset, model lon.