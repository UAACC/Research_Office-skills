# Example: one slide, done in full

The notes for slide 1 of `research-deck/examples/industrial_example.py` (a full-slide main table). The user writes in Chinese, so Part 1 is in Chinese; Part 2 is in English. It comes from a real report; the paths under 出处 point into that project.

What to notice in Part 1:

- It defines every term that appears on the slide, in slide order, and keeps the English term in bold.
- It gives the counts behind the percentages, the rule behind the verdict (a block added because this slide needs it), a correction of an earlier reading, the limits, likely questions with short answers, and a source for each number.
- It says which number was computed for these notes and is not in the records (the 365 correct answers of the original model).

What to notice in Part 2:

- The first paragraph is the conclusion with its numbers. There is no setup before it.
- The second paragraph points at the slide ("the three blue rows", "the two rows above them", "the last row") and does not read the table out.
- Then three numbered points of understanding: where the advertised number really comes from; a first explanation that turned out wrong, and the run that showed it; a comparison the table does not make by itself (the settings cost almost as much as the compression). These carry the depth of the work.
- Then the verdict with the rule behind it, one caution, and a bridge to the next slide.
- It is 359 words, under three minutes. No symbol that cannot be said: the slide's "≈ Opus 4.6" becomes "about equal to Opus 4.6".

---
## Slide 1: Reasoning and coding exams

> On the three exams behind "≈ Opus 4.6", the 2-bit model scores 85.7 to 88.0; with Linger's own settings, 82.3

### Part 1. Background and facts (中文, not read aloud)

**这一页检验的是哪句宣传**

- Linger 的 README 写：一台 24 GB 显卡加 64 GB 内存的机器上，Qwen3.8-Flash-Next 的 2-bit 版综合分 58.8，约等于 Claude Opus 4.6（59.7）。
- 这个分数用的是 AIHOT 的标尺。AIHOT 是一个第三方排行榜，把别人做的 20 项考试汇总成一个分。原版模型在上面是 60.0。Linger 把相差 3 分以内算作同一水平。
- 58.8 没有人测过。它是 60.0 × 0.957。0.957 是 89.16 ÷ 93.12，也就是 2-bit 版三门考试的平均分，除以原版同样三门的平均分。

**幻灯片上每个词的意思**

- **Original, 16-bit**：Qwen 发布的原版模型，每个权重用 16 位存。
- **2-bit**：压缩过的版本，每个权重大约只占 2 位，所以放得进 24 GB 的显卡。文件名是 GSQ-RCO IQ2_XS，前一半是压缩方法的名字，后一半是文件格式里的档位名。
- **The quantizer（压缩者）**：做出这个 2-bit 文件的人。他在模型页面上公布了三门考试的成绩，就是表的前两行。
- **AIME25**：2025 年美国数学邀请赛的 30 道题，答案是 0 到 999 的整数。一题就是 3.3 分。
- **GPQA-Diamond**：198 道研究生水平的物理、化学、生物四选一。
- **LiveCodeBench v6**：175 道编程题。运行模型写的代码，通过全部隐藏测试才算对。我们的答案是在集群上判的。
- **One pass**：每道题只答一遍，没有重复，所以没有重复实验给出的误差范围。
- **Thinking 和 output cap（回复上限）**：这个模型先思考再回答。回复上限是它最多能写多少 token，思考和答案加在一起算。
- **The engine（引擎）**：实际运行模型的程序，这里是 PolyStrata 0.1.66，Linger 安装的就是它。它有一条和本页有关的规则：思考写到回复上限的四分之三时，引擎强行结束思考，模型必须就手头的内容作答。上限 60,000 时是 45,000，上限 120,000 时是 90,000，上限 32,768 时是 24,576。
- **Model defaults**：思考打开，采样参数用 Qwen 模型卡推荐的值。
- **Linger's settings**：Linger 给这个模型传的两个值，思考强度 low，回复上限 32,768。
- **120,000 "the PC's maximum"**：这台机器上引擎的窗口是 131,072 个 token，题目和回复加在一起不能超过它。
- **Claude Opus 4.6 那一行**：公开的排行榜和报告里的成绩，不是我们测的。范围是我们根据这些来源自己定的。

**判定规则（第一次运行之前写下的）**

- 站得住：三门平均 86 以上，并且每一门都不低于 Opus 范围下沿减 4 分，也就是 89、84、82。
- 站不住：平均低于 84，或者有一门比下沿低 8 分以上。
- 其余情况：分不出来。

**表后面的数字**

| 哪一次 | AIME25 | GPQA-Diamond | LiveCodeBench v6 | 403 题里答对 | 平均 | 判定 | 换算到 Linger 的标尺 | 小时 |
|---|---|---|---|---|---|---|---|---|
| 压缩者报的 2-bit | 29 | 173 | 146 | 348 | 89.16 | | 58.8 | |
| 我们，上限 60,000 | 27 | 169 | 143 | 339 | 85.69 | 分不出来：平均不到 86 | 55.2 | 19.5 |
| 我们，上限 120,000 | 29 | 172 | 141 | 342 | 88.04 | 分不出来：编程 80.57 不到 82 | 56.7 | 26.9 |
| 我们，Linger 的设置 | 26 | 162 | 137 | 325 | 82.26 | 站不住：平均不到 84 | 53.0 | 9.2 |

- "换算到 Linger 的标尺"用的是和它一样的算法：60.0 × 我们的平均 ÷ 93.12。
- 考试期间的速度：每秒 110 到 120 个 token。
- 压缩本身丢了多少题：按压缩者报的成绩换算，原版是 30 + 182 + 153 = 365 题，2-bit 版是 348 题，差 17 题。365 是我按百分比和题量算出来的，压缩者只给了百分比。

**关于回复上限，我们学到了什么**

- 被引擎截断思考的题：上限 60,000 时 403 题里有 95 题，上限 120,000 时 34 题，Linger 的设置下 114 题。
- 上限 60,000 时，被截断的 95 题只对了 50 题；其余 308 题对了 289 题，94%。所以我们一开始说回复上限是分数低的一大原因。
- 后来把上限翻倍，403 题全部重做。净多对 3 题，339 变成 342。原来被截断的 95 题从对 50 题变成对 53 题，其余 308 题还是 289 题。
- 所以被截断的题大多是模型本来就做不出的题：难题想得久。被截断是表现，不是原因。我们改掉了之前的说法。
- 上限 120,000 时按思考长度分的正确率。GPQA：45,000 token 以内 94.3%，45,000 到 90,000 之间 65.5%，在 90,000 处被截断的 36.4%。编程题：93.3%、74.3%、19.0%。
- 上限加大后平均分还是涨了 2.35 分，其中大部分来自 AIME25：30 题里多对 2 题，这一门就是 6.7 分。
- 上限太低确实会丢分：Linger 的设置比默认少对 14 题，325 对 339。它换来的是时间：9.2 小时对 19.5 小时。

**局限**

- 只算抽样误差，95% 区间：GPQA 上下约 4.9 分，编程题上下约 5.7 分。AIME25 一题就是 3.3 分。
- 我们最好的一次比压缩者少对 6 题，其中 5 题在编程。集群判分时标出我们有 4 道编程题的错可能是自己的判分环境造成的，所以编程题最多是 175 题对 145 题。
- Opus 那一行是表里最软的一行：公开成绩，各家的测法不一样。

**可能被问到的问题**

- 为什么第一次把上限定在 60,000：没有依据。方案里估计每题要想 1 万个 token，写脚本时取了 6 倍当默认值，没有去对官方推荐值，当时也不知道引擎的四分之三规则。Qwen 模型卡推荐的值是按 100 万 token 的窗口写的，这台机器的窗口只有 131,072，用不了。
- "分不出来"是什么意思：按事先写下的规则，既没有达到"站得住"的门槛，也没有差到"站不住"。差距在抽样误差之内，再测一遍可能落在线的任何一边。
- 为什么不自己测 Opus 4.6：要付费调用接口，这次没有做，用的是公开成绩。所以这一行只能当参照，不能当对照实验。
- 和压缩者差的 6 题说明什么：说明不了太多。GPQA 差 1 题、编程差 5 题，都在抽样误差之内；两边用的引擎和判分环境也不一样。

**出处**

- `README.md` 第 2 节（压缩者报的两行、Opus 的范围）、第 3 节（判定规则）、4.2、4.6、4.12（上限 60,000）、4.21、4.24 到 4.26（上限 120,000）、4.13、4.14、4.19（Linger 的设置）；`lcb-grading/*.json`（编程题的题数）。
- `BRIEFING.md` 是同一批内容的完整中文版，带可能被问到的问题和回答。

### Part 2. Script (English, read aloud)

The claim "about equal to Opus 4.6" does not hold up in our test. On the three exams behind the claim, the 2-bit model scores 85.7 to 88.0 with its default settings. With the settings that Linger gives it, it scores 82.3. The claim rests on 89.2.

You can see this in the three blue rows. They are our runs: 403 questions on our own RTX 4090, with the engine that Linger uses. The two rows above them were reported by the person who made the 2-bit file. The last row is Opus 4.6 from public reports. We did not run it. On the science questions and on coding, all three of our runs are below its range.

Now, what we understand. First, where the claim comes from. Nobody measured the advertised 58.8. It is the original model's score, 60.0, times 0.957. And 0.957 is the ratio of the first two rows: 89.16 divided by 93.12. So the whole claim stands on these three exams. That is why we repeated exactly these.

Second, why we are lower. Our first answer was wrong, and that is the most useful thing we learned. The engine stops the model's thinking at three quarters of the output cap. With our first cap this happened on 95 questions, and only about half of those were right. So we blamed the cap. Then we doubled the cap and ran all 403 questions again. We gained 3 questions. The questions that get cut are the hard ones, which the model cannot solve anyway. Being cut is a symptom, not the cause.

Third, the settings cost almost as much as the compression. Linger gives this model low thinking and a small cap. That loses 14 questions. The compression itself loses 17, by the reported numbers. What the settings buy is time: about 9 hours instead of almost 20.

We wrote the rule for "about equal" before the first run. By that rule, the two default runs are inconclusive, and Linger's own settings do not hold. One caution: each exam was run once, and the Opus row is not ours.

The next slide is the second benchmark: memory.
