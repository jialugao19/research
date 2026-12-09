---
title: R011 · 双频输入与模型结构的三轮消融
date: '2026-12-09'
summary: 在 204 个 Test 日上, 盘口是单独加入时贡献最大的秒频特征组. 在 10 秒粒度下, 将历史从 120 秒延长至 300 秒使 Test IC 从 0.08852 提高到 0.09694.
tags:
- R011
- A-share
- GRU
- Transformer
featured: false
---

## 摘要

在 204 个 Test 日上, 盘口是单独加入时贡献最大的秒频特征组. 在 10 秒粒度下, 将历史从 120 秒延长至 300 秒使 Test IC 从 0.08852 提高到 0.09694.

## 研究背景与目标

检验盘口、价格与成交特征的独立和条件贡献, 并在配对基线上识别截面表示、token、编码器和历史窗口的影响. 三轮各从头训练 10 个配置.

## 数据与方法

2021-2023 年训练, 2024 年 1-2 月 Validation, 3-12 月 Test. 标签为 t+1 到 t+11 分钟的收盘价对数收益. 样本沿用 R010 临板过滤池. Validation 取最近 20 日 IC 均值减 0.5 倍总体标准差选模. IC 和 RankIC 逐日等权平均, Top20 按同分钟选入股票的简单收益和与有效计数汇总, 单位 bps. 各行的基线与实验在相同股票分钟上评价.

## 主要结果

### 第一轮 · 秒频特征与截面机制

| 快照 / 配置 | 配对基线 | 实验改动 | Test IC | Test RankIC | Top20 (bps) |
| --- | --- | --- | --- | --- | --- |
| exp_265 / context | exp_274 / local | 模型改动. 将股票自身的 GRU 表示与 leave-one-out 截面 z-score 拼接. | 0.08073 | 0.04408 | 22.28 |
| exp_275 / price | exp_265 / context | 双频输入. 秒频分支仅启用价格 (mid return, 1 列). | 0.07755 | 0.04191 | 20.24 |
| exp_269 / trades | exp_265 / context | 双频输入. 秒频分支仅启用成交 (成交额和买卖量失衡, 2 列). | 0.08564 | 0.05006 | 23.21 |
| exp_270 / book | exp_265 / context | 双频输入. 秒频分支仅启用盘口 (价差、深度、失衡、委托和报价年龄, 7 列). | 0.09475 | 0.05912 | 24.78 |
| exp_272 / without-price | exp_262 / 全部秒频 | 输入改动. 屏蔽价格 (mid return, 1 列). | 0.09396 | 0.05952 | 24.74 |
| exp_276 / without-trades | exp_262 / 全部秒频 | 输入改动. 屏蔽成交 (成交额和买卖量失衡, 2 列). | 0.09419 | 0.05823 | 24.93 |
| exp_266 / without-book | exp_262 / 全部秒频 | 输入改动. 屏蔽盘口 (价差、深度、失衡、委托和报价年龄, 7 列). | 0.08765 | 0.05054 | 23.70 |
| exp_274 / local | exp_265 / context | 模型改动. 移除统计 Context, 仅使用该股票的分钟 GRU 末状态. | 0.06810 | 0.02937 | 18.10 |
| exp_271 / attention | exp_274 / local | 模型改动. 对同分钟所有股票的 GRU 表示增加 6 头 Attention. | -0.00005 | 0.00127 | 0.09 |
| exp_273 / context-attention | exp_265 / context | 模型改动. 在统计 Context 旁增加股票 Attention, 两者并行读取局部表示. | -0.00132 | -0.02019 | -0.60 |

完整秒频 exp_262 的 Test IC 为 0.09735, 仅分钟 + Context 为 0.08073. 单独加入盘口使 Top20 提高 2.50 bps, 从完整分支移除盘口使 Top20 降低 1.93 bps. 仅开启股票 Attention 的 Test IC 接近零. 部分 Attention 候选在 Validation 出现整日常数预测, 按归档规则退出选模.

### 第二轮 · 分钟表示与秒频粒度

| 快照 / 配置 | 配对基线 | 实验改动 | Test IC | Test RankIC | Top20 (bps) |
| --- | --- | --- | --- | --- | --- |
| exp_283 / gru-z | exp_262 | 输入改动. 将分钟 pooled 特征改为同期截面 z-score, 保留时钟列. | 0.08734 | 0.04621 | 24.81 |
| exp_286 / gru-both | exp_262 | 输入改动. 将 41 列 pooled 与 40 列截面 z-score 拼为 81 列. | 0.07792 | 0.04509 | 20.33 |
| exp_285 / feature-z | exp_250 | 输入改动. 将分钟 pooled 特征改为同期截面 z-score, 保留时钟列. | 0.07456 | 0.05172 | 18.93 |
| exp_284 / feature-both | exp_250 | 输入改动. 将 41 列 pooled 与 40 列截面 z-score 拼为 81 列. | 0.05153 | 0.03441 | 12.08 |
| exp_281 / history60 | exp_262 | 输入改动. 将 1 秒粒度窗口由 120 秒缩短为 60 秒. | 0.09188 | 0.05505 | 24.61 |
| exp_282 / history30 | exp_262 | 输入改动. 将 1 秒粒度窗口由 120 秒缩短为 30 秒. | 0.09189 | 0.05623 | 24.05 |
| exp_287 / grain2 | exp_262 | 输入改动. 将 120 秒窗口按 2 秒聚合, 由 120 步变为 60 步. | 0.09616 | 0.06149 | 25.43 |
| exp_288 / grain5 | exp_262 | 输入改动. 将 120 秒窗口按 5 秒聚合, 由 120 步变为 24 步. | 0.09670 | 0.06139 | 25.47 |
| exp_289 / grain10 | exp_262 | 输入改动. 将 120 秒窗口按 10 秒聚合, 由 120 步变为 12 步. | 0.08852 | 0.05183 | 23.45 |
| exp_290 / book-grain5 | exp_270 / book | 输入改动. 将 120 秒窗口按 5 秒聚合, 由 120 步变为 24 步. 仅保留盘口. | 0.09396 | 0.05892 | 24.75 |

分钟截面 z-score 提升 iTransformer 的 Test IC, 同一改动降低 GRU 的 Test IC. 将 120 秒窗口压缩到 24 个 5 秒步时, 短测吞吐比 1 秒粒度提高 10.7%, Top20 降低 0.16 bps.

### 第三轮 · 编码结构与历史窗口

| 快照 / 配置 | 配对基线 | 实验改动 | Test IC | Test RankIC | Top20 (bps) |
| --- | --- | --- | --- | --- | --- |
| exp_292 / feature-z-l2 | exp_285/feature-z | 模型改动. feature-token Transformer 深度由 3 层改为 2 层. | 0.07701 | 0.05398 | 19.58 |
| exp_293 / feature-z-l4 | exp_285/feature-z | 模型改动. feature-token Transformer 深度由 3 层改为 4 层. | 0.07340 | 0.05133 | 18.22 |
| exp_294 / patch-z-l2 | exp_292/feature-z-l2 | 模型改动. 保持 2 层, 由特征 token 换为 5 分钟滑动 patch. | 0.07540 | 0.05083 | 18.78 |
| exp_295 / patch-z-l3 | exp_285/feature-z | 模型改动. 保持 3 层, 由特征 token 换为 5 分钟滑动 patch. | 0.07258 | 0.05090 | 17.99 |
| exp_296 / sec-attn-g2 | exp_287/grain2 | 模型改动. 在 2 秒粒度下用单层 RoPE Transformer 取代秒频 GRU. | 0.09039 | 0.05347 | 24.41 |
| exp_297 / sec-attn-g5 | exp_288/grain5 | 模型改动. 在 5 秒粒度下用单层 RoPE Transformer 取代秒频 GRU. | 0.09431 | 0.05810 | 24.77 |
| exp_298 / sec300-g5 | exp_288/grain5 | 输入改动. 保持 5 秒粒度, 秒频历史由 120 秒延长至 300 秒. | 0.09837 | 0.06276 | 26.03 |
| exp_299 / sec300-g10 | exp_289/grain10 | 输入改动. 保持 10 秒粒度, 秒频历史由 120 秒延长至 300 秒. | 0.09694 | 0.06207 | 25.48 |
| exp_300 / min30-g5 | exp_288/grain5 | 输入改动. 秒频维持 120 秒和 5 秒粒度, 分钟历史由 60 改为 30 分钟. | 0.09267 | 0.05774 | 24.72 |
| exp_301 / min120-g5 | exp_288/grain5 | 输入改动. 秒频维持 120 秒和 5 秒粒度, 分钟历史由 60 改为 120 分钟. | 0.10466 | 0.04996 | 24.66 |

![第三轮十项实验与同键基线的日均 Test IC](images/paired-test-ic.png "空心点为配对基线, 实心点为实验. min120-g5 使用其长窗共同子集.")

### 配对补充

所有差值方向按对照名从前者减后者. 第一轮的条件贡献按完整模型减去屏蔽该组后的模型计算.

| 轮次 | 对照 | IC 差 | RankIC 差 | Top20 差 (bps) |
| --- | --- | --- | --- | --- |
| 第一轮 | all-minus-minute | +0.016611 | +0.017417 | +3.350 |
| 第一轮 | price-alone | -0.003188 | -0.002177 | -2.039 |
| 第一轮 | trades-alone | +0.004911 | +0.005980 | +0.930 |
| 第一轮 | book-alone | +0.014016 | +0.015038 | +2.497 |
| 第一轮 | price-conditional | +0.003386 | +0.001983 | +0.888 |
| 第一轮 | trades-conditional | +0.003154 | +0.003275 | +0.703 |
| 第一轮 | book-conditional | +0.009695 | +0.010956 | +1.932 |
| 第一轮 | context-alone | +0.012632 | +0.014718 | +4.184 |
| 第一轮 | attention-alone | -0.068153 | -0.028096 | -18.002 |
| 第一轮 | context-given-attention | -0.001272 | -0.021459 | -0.695 |
| 第一轮 | attention-given-context | -0.082057 | -0.064273 | -22.880 |
| 第一轮 | interaction | -0.013904 | -0.036177 | -4.878 |
| 第二轮 | gru-z | -0.010003 | -0.015291 | -0.820 |
| 第二轮 | gru-both | -0.019428 | -0.016414 | -5.302 |
| 第二轮 | feature-z | +0.005648 | +0.012610 | +0.697 |
| 第二轮 | feature-both | -0.017385 | -0.004700 | -6.151 |
| 第二轮 | history60 | -0.005464 | -0.006452 | -1.023 |
| 第二轮 | history30 | -0.005450 | -0.005274 | -1.578 |
| 第二轮 | grain2 | -0.001181 | -0.000008 | -0.201 |
| 第二轮 | grain5 | -0.000643 | -0.000107 | -0.159 |
| 第二轮 | grain10 | -0.008829 | -0.009668 | -2.183 |
| 第二轮 | book-grain5 | -0.000785 | -0.000197 | -0.032 |
| 第二轮 | gru-both-minus-z | -0.009425 | -0.001123 | -4.482 |
| 第二轮 | feature-both-minus-z | -0.023033 | -0.017311 | -6.848 |
| 第二轮 | history60-minus30 | -0.000014 | -0.001178 | +0.555 |
| 第二轮 | grain2-minus-history60 | +0.004283 | +0.006445 | +0.822 |
| 第二轮 | grain5-minus2 | +0.000538 | -0.000100 | +0.042 |
| 第二轮 | grain10-minus5 | -0.008185 | -0.009561 | -2.024 |
| 第二轮 | book-compression-interaction | -0.000142 | -0.000090 | +0.128 |

第三轮 sec300-g5 同时对照 exp_288/grain5 (固定粒度) 和 exp_287/grain2 (固定 60 步). 相对后者, IC 增加 0.002205, Top20 增加 0.605 bps. 该对照同时改变物理历史与采样间隔.

## 限制与适用边界

单 seed, 单 epoch, 2024 年原 Test. min120-g5 只保留日内完整窗口, 共同子集有 107,933,131 个股票分钟和 100,045,436 个有效标签. 训练覆盖、截面同伴和更新数随窗口改变. 三份归档均为结果级归档. 2025 年 OOS、交易成本和策略净收益尚未评估.

## 结论

同一测试池中, 盘口和分钟统计 Context 对 GRU 的改善最明确. 改变标准化方式的效果依赖分钟主干. 在第三轮配对中, 2 层 feature-token 优于 3 层, 两个粒度的秒频 Attention 均落后各自的 GRU, 300 秒历史在两种粒度下均改善 Top20.

## 附录

归档版本: ashare-gru-10min-1min 下的 r011-gru-ablation, r011-wave2 和 r011-wave3. 每份归档通过 SHA256SUMS 固定逐日指标、配对表、选中权重身份和资源记录.

### 运行配置和配对基线

| 快照 | 变体 | 实际训练与选模 | 同键基线绝对指标 |
| --- | --- | --- | --- |
| exp_265 | context | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.06810, Test RankIC 0.02937, Top20 18.10 bps. |
| exp_275 | price | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.08073, Test RankIC 0.04408, Top20 22.28 bps. |
| exp_269 | trades | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.08073, Test RankIC 0.04408, Top20 22.28 bps. |
| exp_270 | book | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.08073, Test RankIC 0.04408, Top20 22.28 bps. |
| exp_272 | without-price | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.09735, Test RankIC 0.06150, Top20 25.63 bps. |
| exp_276 | without-trades | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.09735, Test RankIC 0.06150, Top20 25.63 bps. |
| exp_266 | without-book | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.09735, Test RankIC 0.06150, Top20 25.63 bps. |
| exp_274 | local | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.08073, Test RankIC 0.04408, Top20 22.28 bps. |
| exp_271 | attention | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 11,705. | 配对基线: Test IC 0.06810, Test RankIC 0.02937, Top20 18.10 bps. |
| exp_273 | context-attention | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 11,705. | 配对基线: Test IC 0.08073, Test RankIC 0.04408, Top20 22.28 bps. |
| exp_283 | gru-z | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.09735, Test RankIC 0.06150, Top20 25.63 bps. |
| exp_286 | gru-both | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 46,819. | 配对基线: Test IC 0.09735, Test RankIC 0.06150, Top20 25.63 bps. |
| exp_285 | feature-z | seed 7, 1 epoch, LR 0.0003, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.06892, Test RankIC 0.03911, Top20 18.23 bps. |
| exp_284 | feature-both | seed 7, 1 epoch, LR 0.0003, weight decay 0.01, fp16. 选中 step 11,705. | 配对基线: Test IC 0.06892, Test RankIC 0.03911, Top20 18.23 bps. |
| exp_281 | history60 | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.09735, Test RankIC 0.06150, Top20 25.63 bps. |
| exp_282 | history30 | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.09735, Test RankIC 0.06150, Top20 25.63 bps. |
| exp_287 | grain2 | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.09735, Test RankIC 0.06150, Top20 25.63 bps. |
| exp_288 | grain5 | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.09735, Test RankIC 0.06150, Top20 25.63 bps. |
| exp_289 | grain10 | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.09735, Test RankIC 0.06150, Top20 25.63 bps. |
| exp_290 | book-grain5 | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.09475, Test RankIC 0.05912, Top20 24.78 bps. |
| exp_292 | feature-z-l2 | seed 7, 1 epoch, LR 0.0003, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.07456, Test RankIC 0.05172, Top20 18.93 bps. |
| exp_293 | feature-z-l4 | seed 7, 1 epoch, LR 0.0003, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.07456, Test RankIC 0.05172, Top20 18.93 bps. |
| exp_294 | patch-z-l2 | seed 7, 1 epoch, LR 0.0003, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.07701, Test RankIC 0.05398, Top20 19.58 bps. |
| exp_295 | patch-z-l3 | seed 7, 1 epoch, LR 0.0003, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.07456, Test RankIC 0.05172, Top20 18.93 bps. |
| exp_296 | sec-attn-g2 | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.09616, Test RankIC 0.06149, Top20 25.43 bps. |
| exp_297 | sec-attn-g5 | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.09670, Test RankIC 0.06139, Top20 25.47 bps. |
| exp_298 | sec300-g5 | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.09670, Test RankIC 0.06139, Top20 25.47 bps. |
| exp_299 | sec300-g10 | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.08852, Test RankIC 0.05183, Top20 23.45 bps. |
| exp_300 | min30-g5 | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 105,343. | 配对基线: Test IC 0.09670, Test RankIC 0.06139, Top20 25.47 bps. |
| exp_301 | min120-g5 | seed 7, 1 epoch, LR 0.001, weight decay 0.01, fp16. 选中 step 66,085. | 配对基线: Test IC 0.10316, Test RankIC 0.05201, Top20 24.99 bps. |
