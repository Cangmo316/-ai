# Somna 静眠 · 软著材料生成器

针对 `C:\Users\余云飞\unity\somna`（Somna 静眠 Web 平台）生成软著四份材料，
版式对齐参考件《革兰氏染色虚拟仿真实验系统 V1.5》。

## 三个脚本

```bash
python docs/copyright/somna/gen-source.py   # 02 源程序（60 页，每页 50 行）
python docs/copyright/somna/gen-manual.py   # 03 说明书（18 页，10 章，17 表，4 图）
python docs/copyright/somna/gen-form.py     # 01 申请表 + 04 材料清单
```

输出目录：`E:\ppt\Somna软著材料\`

## 这个项目特有的三个坑

1. **长行会折行，折行就让每页行数失控**。仓库里最长一行 249 个"单位"
   （中文按 2、ASCII 按 1），7pt 时要 872pt，A4 去掉 1.5cm 边距只有 510pt。
   做法是先在程序里按 130 单位硬折行，物理行固定，Word 不再折。

2. **行距要刚好让一页放 50 行**。可用高度 26.2cm = 742.7pt，50 行 → 每行 14.7pt。
   设 13pt 会挤进 56 行、页数掉到 54；设 14.85pt 只能放 49 行、页数变 62。
   14.7pt 是实测出来的那个值。

3. **横屏截图比竖屏好排**。参考件里手机截图要并排才够行数；
   这边的界面图是 1650×985（1.68），单张居中 9cm 就够清楚，
   一页放一张仍有 30 行以上正文。

## 说明书的事实来源

  9 个路由页面   src/App.tsx 与 docs/ARCHITECTURE.md 第 4 节
  13 张数据表     server/prisma/schema.prisma
  30 个接口路径    server/src/routes*.ts 里的 `${BASE}/...`
  97 项自检       server/scripts/smoke.ts 的 check() 调用
  8 场景 / 26 音轨 / 9 处方 / 4 账号 / 90 指标 / 367 遥测
                  server/prisma/dev.db 实测行数
  15091 行源码    src + server/src + tools，73 个文件

改软件名称或版本号：三个脚本顶部的常量要一起改，否则页眉与申请表会对不上。