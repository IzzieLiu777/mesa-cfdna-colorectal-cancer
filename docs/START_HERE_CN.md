# 启动项目

## 1. 解压并启动Jupyter

将文件解压到新目录，保留 `mesa_crc_v0_1_1` 的文件夹结构。在终端运行：

```bash
cd /实际解压位置/mesa_crc_v0_1_1
source ~/Documents/MESA_project/.venv/bin/activate
jupyter lab
```

把“实际解压位置”换成Finder中的真实路径。也可以输入 `cd ` 后将文件夹拖入终端。

## 2. 数据位置

默认读取下载文件夹中的 `processed_data_202312.zip` 和
`13073_2023_1280_MOESM1_ESM.xlsx`。数据压缩包无需解压。
其他位置的配置方法见README。

## 3. 按顺序运行

1. `notebooks/01_data_audit.ipynb`：数据和样本身份检查。
2. `notebooks/02_baseline_models.ipynb`：内部验证及对照模型。
3. `notebooks/03_fixed_evaluation.ipynb`：固定跨组评估和结果图。

每本Notebook独立读取输入；按顺序运行、关闭不用的内核可减少内存占用。

## 4. 查看输出

`results/` 保存新生成的汇总表和图，`artifacts/` 保存模型、特征顺序、
样本划分清单及逐样本预测。原项目保持不变。
`reports/recorded_results/` 保存原计算的汇总参考，`reports/validation.json`
记录执行验证及本次文字修订检查。

## 5. 阅读方法与结论

研究设计、队列关系和结论限制统一放在
[METHODS_AND_LIMITATIONS.md](METHODS_AND_LIMITATIONS.md)。
README说明数据、环境和发布文件；本文件只负责启动操作。
