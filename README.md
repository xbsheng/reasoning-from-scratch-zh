# Build A Reasoning Model (From Scratch) — 中文翻译

> 本仓库是 [rasbt/reasoning-from-scratch](https://github.com/rasbt/reasoning-from-scratch) 的中文汉化版本。

📖 **原书**: [Build a Reasoning Model (From Scratch)](https://www.manning.com/books/build-a-reasoning-model-from-scratch) by Sebastian Raschka (Manning, 2026)

## 翻译说明

- **翻译范围**: 所有 Markdown 单元格（标题、说明、注释）
- **未翻译内容**: 代码单元格、LaTeX 公式、URL 保持原样
- **技术术语**: 采用「中文(English)」格式，如：强化学习 (Reinforcement Learning)
- **翻译工具**: 使用 OpenAI 兼容 API 自动翻译，每 24 小时同步上游更新

## 章节目录

| 章节 | 主题 | 主要 Notebook | 练习解答 |
|------|------|--------------|---------|
| 第 1 章 | 理解推理模型 | [第一章导读](#第一章导读) | — |
| 第 2 章 | 使用预训练 LLM 生成文本 | [Notebook](ch02/01_main-chapter-code/ch02_main.ipynb) | [练习解答](ch02/01_main-chapter-code/ch02_exercise-solutions.ipynb) |
| 第 3 章 | 评估推理模型 | [Notebook](ch03/01_main-chapter-code/ch03_main.ipynb) | [练习解答](ch03/01_main-chapter-code/ch03_exercise-solutions.ipynb) |
| 第 4 章 | 通过推理时缩放改进推理 | [Notebook](ch04/01_main-chapter-code/ch04_main.ipynb) | [练习解答](ch04/01_main-chapter-code/ch04_exercise-solutions.ipynb) |
| 第 5 章 | 通过自我精炼进行推理时缩放 | [Notebook](ch05/01_main-chapter-code/ch05_main.ipynb) | [练习解答](ch05/01_main-chapter-code/ch05_exercise-solutions.ipynb) |
| 第 6 章 | 使用强化学习训练推理模型 | [Notebook](ch06/01_main-chapter-code/ch06_main.ipynb) | [练习解答](ch06/01_main-chapter-code/ch06_exercise-solutions.ipynb) |
| 第 7 章 | 改进 GRPO 强化学习 | [Notebook](ch07/01_main-chapter-code/ch07_main.ipynb) | [练习解答](ch07/01_main-chapter-code/ch07_exercise-solutions.ipynb) |
| 第 8 章 | 蒸馏推理模型以实现高效推理 | [Notebook](ch08/01_main-chapter-code/ch08_main.ipynb) | [练习解答](ch08/01_main-chapter-code/ch08_exercise-solutions.ipynb) |
| 第 3 章附 | 高级解析器对比 | [Notebook](ch03/03_advanced-parser/compare_with_current_parser.ipynb) | — |
| 附录 A | 参考文献与延伸阅读 | [正式版目录](https://www.manning.com/books/build-a-reasoning-model-from-scratch) | — |
| 附录 B | 练习解答 | 见各章的本地解答链接 | — |
| 附录 C | Qwen3 LLM 源代码 | [Notebook](chC/01_main-chapter-code/chC_main.ipynb) | — |
| 附录 D | 使用更大的 LLM | [Notebook](chD/chD_main.ipynb) | — |
| 附录 E | 批处理与吞吐量导向的执行 | [Notebook](chE/chE_main.ipynb) | — |
| 附录 F | LLM 评估的常见方法 | [Notebook](chF/01_main-chapter-code/chF_main.ipynb) | — |
| 附录 G | 构建聊天界面 | [覆盖说明](#版本与附录-g) | — |

## 第一章导读

第一章用训练阶段与推理阶段来理解推理模型。基础模型从通用文本学习预测下一个 token。要提高它在有明确判据的多步任务上的表现，可以在训练时用示范或可验证奖励调整模型，也可以在推理时投入更多采样与检查。一次正确答案只能说明结果正确。验证器、答案提取规则和采样预算都会影响对模型能力的判断。

阅读第 2–5 章时，可以先建立可比较的基础模型和评测集，再对照采样、自一致性和自我精炼各用了多少预算。第 6–8 章改变了训练信号或模型大小，继续用同一评测口径才能比较收益。

来源：[Manning 正式版目录](https://www.manning.com/books/build-a-reasoning-model-from-scratch) · [作者配套代码](https://github.com/rasbt/reasoning-from-scratch/tree/4a43236459670b92989a5771a9ca31c506ab0c9c)

## 作者配套录像

作者的 [公开播放列表](https://www.youtube.com/playlist?list=PLfrHAQCRxtUs) 对应正式版第 1–8 章。

| 章 | 录像 | 对照重点 |
| --- | --- | --- |
| 1 | [动机与运行环境](https://www.youtube.com/watch?v=Kh9mqTzjuEQ) | 从基本生成任务进入推理模型。 |
| 2 | [基础模型、生成与 KV 缓存](https://www.youtube.com/watch?v=BJua0yjO5dk) | 用缓存重复利用前序 token 的键和值。 |
| 3 | [构建验证器](https://www.youtube.com/watch?v=JQJ_8_jSAoY) | 将答案提取与正确性判断纳入评测流程。 |
| 4 | [采样与自一致性](https://www.youtube.com/watch?v=t5y-kS9nNxU) | 记录候选数量，对候选答案聚合投票。 |
| 5 | [对数概率打分与自我精炼](https://www.youtube.com/watch?v=TVMyOJ_3Gxo) | 分别观察直接打分和迭代修正。 |
| 6 | [使用可验证奖励实现 GRPO](https://www.youtube.com/watch?v=237Hf7Q3lgg) | 从采样和打分走到组内相对优势。 |
| 7 | [GRPO 的度量、裁剪与 KL 项](https://www.youtube.com/watch?v=VxfUrUrrczs) | 同时观察训练稳定性和评测指标。 |
| 8 | [蒸馏推理模型](https://www.youtube.com/watch?v=msp69FR5NZs) | 比较教师数据、小模型表现与推理成本。 |

## 版本与附录 G

Manning 正式版于 2026 年 6 月出版。本地同步基线为上游 [4a43236](https://github.com/rasbt/reasoning-from-scratch/tree/4a43236459670b92989a5771a9ca31c506ab0c9c)。该提交已经包含上游附录 G，中文 Notebook 目录当前未收录其示例。附录使用 Chainlit 把文本生成接入聊天界面，并区分单轮生成与携带对话历史的多轮交互。做多轮练习时可以检查历史是否按轮次拼接，以及开启新会话后模型是否仍会看到上一会话的内容。[附录 G 的上游示例](https://github.com/rasbt/reasoning-from-scratch/tree/4a43236459670b92989a5771a9ca31c506ab0c9c/chG)

原版信息以 Manning 书页为准。代码更新可对照 [作者修订记录](https://github.com/rasbt/reasoning-from-scratch/commits/main/)。

## 自动同步

本仓库通过 GitHub Action 每日自动同步上游仓库的更新：

1. 每天北京时间 00:00 检查上游是否有新提交
2. 对比 `.ipynb` 文件，定位变更的 Markdown 单元格
3. 仅重新翻译**内容有变化**的单元格（增量翻译，节省 token）
4. 自动创建 PR 等待人工审核合并

```
上游更新 → 检测变更 → 增量翻译 → 生成 PR → 人工审核 → 合并
```

## 贡献翻译

欢迎提 PR 改善翻译质量！特别关注：

- 技术术语翻译是否准确
- 长句是否通顺
- 格式是否保持一致

## 致谢

感谢 [Sebastian Raschka](https://sebastianraschka.com/) 创建了这个优秀的开源教程。

## 引用

```bibtex
@book{build-reasoning-model-from-scratch,
  author       = {Sebastian Raschka},
  title        = {Build A Reasoning Model (From Scratch)},
  publisher    = {Manning},
  year         = {2026},
  isbn         = {9781633434677},
  url          = {https://www.manning.com/books/build-a-reasoning-model-from-scratch},
  github       = {https://github.com/rasbt/reasoning-from-scratch}
}
```
