---
title: "Viet-LLM-Bench: Task-Specific Error Patterns and Judge Reliability in Vietnamese Evaluation of Chinese LLMs"
author:
  - "Hai Anh Lai"
date: "November 2026"
abstract: |
  Vietnamese-language evaluation of large language models requires more than a single accuracy score: fluent responses can still misinterpret cultural meanings, mistranslate source text, or fail to follow instructions. We study 150 Vietnamese-language prompts in three task groups (Language_AI, Language_Data, and Translation_Data) answered by DeepSeek and Qwen in two runs, yielding 600 outputs. Run 1 was annotated by one human researcher and Run 2 by a Claude-based evaluator; 40 Run 2 outputs also received independent human annotations. We analyze correctness, naturalness, instruction compliance, error severity, and primary error type using prompt-aware permutation tests, multiplicity correction, and human–judge agreement measures. After Holm correction, no overall DeepSeek–Qwen difference was statistically robust. Task group was associated with several outcomes, especially compliance and severity; error-label distributions also differed across groups (Cramér's V = 0.395 for Run 1 and 0.356 for Run 2; permutation p approximately 0.0005 in each). Human–Claude agreement on 40 responses was 92.5% for instruction compliance (kappa = 0.818) and 67.5% for primary error classification (kappa = 0.385). Because runs used different raters and prompts were purpose-built, the results are exploratory rather than causal or a general model ranking. The benchmark illustrates why Vietnamese evaluation should report task-specific errors and validate automated judging by dimension.
keywords:
  - Vietnamese NLP
  - large language models
  - multilingual evaluation
  - LLM-as-a-judge
  - error analysis
  - inter-rater agreement
---

## 1. Introduction

Language models are becoming ordinary tools for translation, document preparation, learning, and information seeking. For a multilingual user, their value is not determined only by whether a model can generate the requested language. A response must also express the intended meaning, respect the requested format, and remain appropriate to the context in which it will be read. When a system is used for Vietnamese, these requirements can become particularly visible in the interpretation of proverbs, social relationships, culturally specific practices, and formal documents. A sentence may look natural at first reading, but the explanation behind it may still be incomplete or mistaken. This is a practical observation, and it also raises a research question: how should such differences in quality be measured?

Over the past decade, multilingual natural language processing has expanded substantially. Large pretrained models have shown that representations learned from many languages can transfer useful information across language boundaries (Conneau et al., 2020; Muennighoff et al., 2023). At the same time, language coverage remains uneven. Joshi et al. (2020) documented the unequal representation of the world's languages in NLP research; Blasi et al. (2022) further demonstrated that this inequality can be observed in the performance and availability of language technologies. The problem is therefore not merely whether Vietnamese is included in a system's list of supported languages. It is also whether evaluations can identify the circumstances under which its outputs remain dependable.

Vietnamese NLP is not an empty field. Earlier research established important linguistic resources, including VnCoreNLP for tokenization and related annotation tasks (Vu et al., 2018), PhoBERT for language-specific pretrained representations (Nguyen & Nguyen, 2020), and ViT5 for Vietnamese text generation (Phan et al., 2022). More recently, the release of PhoGPT has contributed to research on Vietnamese generative models (Nguyen et al., 2023). Vietnamese benchmark development has also progressed. The VMLU Benchmarks, for example, provide a broad assessment of language understanding, reasoning, knowledge, and conversational abilities (Bui et al., 2025). These developments are important because they show that Vietnamese evaluation already has an identifiable research trajectory. The present work does not claim to be the first Vietnamese-language benchmark; instead, it addresses a narrower question concerning task-sensitive linguistic errors and the reliability of automated annotation in an explicitly defined sample of Chinese-developed LLMs.

A second concern arises from the meaning of performance itself. A translation can be grammatically natural yet inaccurate. A cultural explanation can contain relevant facts while failing to answer the precise question. A response can satisfy the requested language and format but introduce unsupported information. Broad accuracy scores flatten these differences. Holistic Evaluation of Language Models (HELM) has emphasized the value of multiple scenarios and multiple measurements (Liang et al., 2023), while large multilingual benchmarks such as XTREME and Belebele illustrate how a choice of tasks affects which capacities become visible (Hu et al., 2020; Bandarkar et al., 2024). Following this perspective, the current study treats correctness, naturalness, compliance, severity, and error type as related but distinct observations.

Evaluation creates its own difficulty. Human annotation can be slow and demanding, especially when the same response must be interpreted using several criteria. Automated LLM judges are attractive because they can assign structured scores at scale. Zheng et al. (2023) and Liu et al. (2023), however, illustrate that judging performance is a problem worth studying in its own right. A model's ability to write plausible explanations should not be confused with its ability to reproduce a human evaluation. Even a strong judge may recognize an omitted instruction more consistently than it distinguishes a semantic error from a pragmatic or cultural error. The evaluator is therefore part of the research design, not a neutral instrument whose decisions are necessarily correct.

This study was developed as an independent Vietnamese-language evaluation project. It tests two selected models—DeepSeek and Qwen—using 150 prompts and two response runs. The prompts were grouped into Language_Data, Translation_Data, and Language_AI, which cover different linguistic and task demands. Run 1 was scored by a human annotator, whereas Run 2 was scored by a Claude-based judge; a separately maintained held-out set enabled comparison of 40 paired human and Claude judgments. This design permits three connected but distinguishable analyses: a paired comparison between models, a comparison among task categories, and an assessment of the judge's agreement with the human evaluator.

The central argument of this paper is modest. We do not attempt to establish a comprehensive ranking of Chinese-developed language models, nor do we infer that an observed task difference reveals an inherent deficit in Vietnamese competence. Rather, we investigate the pattern that appears within this dataset and ask how far the evidence allows us to go. The study is organized around four exploratory questions: (RQ1) whether the two models differ overall in the measured dimensions; (RQ2) whether scores vary across task categories; (RQ3) whether the distribution of primary error labels depends on task category; and (RQ4) whether human–Claude agreement varies across judgment dimensions. These questions connect model performance to annotation reliability. Without the latter, it is difficult to know how confidently the former should be interpreted.

Our contribution is threefold. First, we organize a small but auditable Vietnamese prompt set into operationally defined categories, with all model comparisons paired by prompt. Second, we relate numerical scores to a primary-error taxonomy, allowing the analysis to identify how the observed distribution of mistakes depends on the benchmark task. Third, we evaluate the evaluator: a held-out human–Claude comparison tests whether the automated judge agrees equally well on different annotation dimensions. None of these contributions depends on declaring either model a general winner or on treating the human rater as an infallible gold standard.

## 2. Theoretical Background and Related Research

### 2.1. Language representation is not the same as language evaluation

The presence of a language in multilingual pretraining data does not establish that the model can carry out every task in that language equally well. This distinction follows from the relationship between resources, representation, and assessment. Large multilingual encoders can transfer substantial knowledge across languages (Conneau et al., 2020), and multilingual instruction tuning can improve zero-shot generalization (Muennighoff et al., 2023). Yet the transfer of linguistic patterns is only one part of a successful response. The system must also interpret a communicative goal, decide what information is relevant, and produce output consistent with the user's conditions. If a benchmark tests only one of these requirements, performance on the others may remain uncertain.

Studies of low-resource and underrepresented language technology have repeatedly warned against treating languages as interchangeable experimental settings. Hedderich et al. (2021) showed that limited training data is only one of several challenges in low-resource NLP. Nekoto et al. (2020) emphasized that meaningful language technologies often depend on participation by speakers and communities who understand the relevant linguistic practices. Bender and Friedman (2018) argued for explicit data statements, because the provenance and social context of language data affect what can reasonably be concluded from model behavior. Hovy and Spruit (2016) likewise drew attention to the social consequences of supposedly general NLP methods. On this basis, a smaller evaluation with transparent task boundaries may sometimes provide more interpretable evidence than an aggregate score whose underlying language conditions are unclear.

Vietnamese provides a useful case for this discussion. Its writing system uses the Latin alphabet with tone marks, but orthographic familiarity does not remove difficulties in word segmentation, contextual interpretation, or specialized terminology. The creation of VnCoreNLP (Vu et al., 2018) and PhoBERT (Nguyen & Nguyen, 2020) reflected the value of linguistic resources tailored to Vietnamese rather than relying exclusively on multilingual systems. ViT5 extended this line of work to text generation (Phan et al., 2022), while PhoGPT represented an effort to build a Vietnamese generative model (Nguyen et al., 2023). None of these studies directly answers how the particular DeepSeek and Qwen configurations examined here behave on the selected prompts. They nevertheless establish an important theoretical point: Vietnamese is not simply a translated version of an English benchmark, and evaluation should make room for the forms of meaning and usage that the language carries.

Large-scale multilingual evaluation is equally relevant but serves a different purpose. XTREME assessed cross-lingual transfer using multiple tasks and 40 languages (Hu et al., 2020). FLORES-101 introduced carefully constructed parallel evaluation material for translation across 101 languages (Goyal et al., 2022), while the NLLB project showed the technical and methodological effort involved in expanding machine translation coverage to 200 languages (NLLB Team, 2024). Belebele provided parallel reading comprehension across 122 language variants (Bandarkar et al., 2024). These studies share an emphasis on comparative coverage and controlled data construction. Viet-LLM-Bench, by contrast, does not aim to cover many languages or model families. It investigates the kinds of Vietnamese responses that can be misjudged when a small benchmark includes cultural meaning, translation, and administrative tasks together.

### 2.2. Why Vietnamese meaning cannot be reduced to a fluent sentence

In human communication, the meaning of an expression depends not only on the words that appear, but also on how those words are used. This is particularly clear in proverbs and idiomatic expressions. The Vietnamese phrase “Nước đến chân mới nhảy” can be literally described in terms of water reaching someone's feet, yet its communicative meaning concerns waiting until a situation becomes urgent before taking action. A model that gives only the literal interpretation has not solved the same task as a model that explains the implied behavior. It may use correct Vietnamese grammar and still fail at semantic interpretation.

The benchmark includes prompts of this kind. Language_Data contains idiom meaning and contextual usage, as well as questions involving Tết, family practices, address terms, regional culture, and pragmatics. These are not identical language tasks, and the category name should be understood as a dataset label rather than a claim that all items require the same cognitive mechanism. Some items ask for a straightforward explanation; others require sensitivity to context, speaker intention, or cultural variation. A model may know an expression's dictionary meaning without knowing when the expression is appropriate or what social assumption it carries.

Another example concerns Vietnamese terms of address. Kinship-related words can be used to express age, closeness, respect, and workplace hierarchy. The correct form often depends on the relation between speaker and listener, not on a simple word-to-word correspondence. Administrative language introduces a separate problem: accuracy must be combined with stable register and precise terminology. In these cases, a convincing style can hide an error in the substance of the response. Consequently, a rubric that separates semantic correctness, naturalness, and instruction compliance may identify differences that a holistic impression would overlook.

This distinction has a parallel in machine translation research. BLEU was introduced as an automatic comparison of candidate and reference translations (Papineni et al., 2002), and later methods such as BERTScore and COMET incorporated contextual representations and human evaluation signals (Zhang et al., 2020; Rei et al., 2020). These metrics contributed substantially to evaluation practice, but they measure quality through particular approximations. For tasks involving open-ended explanations, cultural interpretation, or a combination of translation and formatting conditions, a reference answer is useful without necessarily specifying the only acceptable response. The present study therefore uses a reference-informed human rubric rather than treating lexical overlap as the principal outcome.

Research on human translation evaluation also supports examining what kind of mistake occurs. Freitag et al. (2021) showed that expert error-based evaluation can yield conclusions different from less specialized assessments. Their work, grounded in Multidimensional Quality Metrics, is especially relevant to our decision to classify errors instead of measuring only response-level accuracy. The local taxonomy used here is not claimed to be an implementation of MQM. It is a smaller coding scheme adapted to the research prompts, and its categories remain open to reconsideration if multiple annotators have difficulty applying them consistently.

### 2.3. A multidimensional account of model performance

We distinguish four graded outcomes and a categorical description of failure. Correctness concerns whether the response meets the substantive meaning of the task. Naturalness concerns how acceptable the language sounds to a competent reader. Instruction compliance asks whether explicit conditions—such as language, requested format, or completion of an assigned operation—were satisfied. Severity records the magnitude of a detected problem. Primary error type describes what appears to be the most consequential kind of failure.

These distinctions are not merely technical. Consider a prompt requesting a translation. If the model returns the original source sentence without attempting the translation, the decisive problem is failure to perform the requested task; under the local rubric, the primary label can be Instruction_Error. If the model attempts the translation but changes the source meaning, Translation_Error is more suitable. A sentence may be fluent in the target language in either case, so naturalness alone cannot settle correctness. Likewise, an administrative answer may satisfy the requested structure while introducing inaccurate legal or financial terminology. Its compliance score can be high while its correctness score remains lower. Keeping these dimensions separate prevents one favorable property from compensating automatically for another unfavorable property.

The model comparison also requires care. A small mean difference need not imply a meaningful difference in capability, particularly when responses are paired by prompt and many prompts produce equal scores. A benchmark may show a model doing somewhat better on some items and worse on others, leaving the overall average close. This is why the present analysis reports paired tests and confidence intervals rather than treating the model with the larger mean as the winner. It also considers differences by category, since the overall average can conceal where a problem is concentrated. This logic follows the general concern with scenario-sensitive measurement found in HELM (Liang et al., 2023) and the broader multilingual benchmark literature (Hu et al., 2020; Bui et al., 2025).

### 2.4. An LLM judge is a measurement instrument, not a substitute for validation

The practical appeal of LLM judges is clear. When hundreds of generated responses must be evaluated, manual coding may become the most time-consuming part of a study. LLM judges can return structured labels with less effort and can apply the same written rubric repeatedly. Zheng et al. (2023) reported strong correspondence with human preferences under certain controlled judging conditions, while G-Eval demonstrated the potential of structured LLM evaluation for natural language generation (Liu et al., 2023). Prometheus further emphasized the importance of fine-grained score rubrics in judge design (Kim et al., 2024). For translation, Kocmi and Federmann (2023) explored GPT-based evaluation against human quality labels. These studies make automated judging a reasonable method to investigate, not a method that can be assumed accurate for every language or every error category.

A reliability problem appears when the evaluation labels require different levels of interpretation. Instruction compliance is often anchored in visible evidence: the output either uses a required language, follows a mandatory format, or completes a specified transformation. Primary error classification may be less straightforward. An incomplete cultural explanation, for example, could be interpreted as a semantic omission, a cultural misunderstanding, or an instruction violation, depending on which aspect the annotator considers most serious. The disagreement may be about the response, but it may also be about the rubric. Human validation is necessary precisely because these possibilities cannot be distinguished from the judge's output alone.

Inter-rater reliability research offers tools for examining this issue. Cohen (1960) proposed kappa to account for chance agreement in nominal coding, and Cohen (1968) extended the idea to ordered disagreements. Artstein and Poesio (2008) discussed the assumptions and limitations of agreement measures in linguistic annotation. Krippendorff (2004) warned that reliability statistics can be misinterpreted when their mathematical assumptions are ignored; Gwet (2008) showed that high observed agreement and kappa can diverge under certain label distributions. The implication is not that one coefficient is universally preferable. Rather, a paper should report which coefficient is used, why its weighting fits the variable, and what the estimate cannot establish.

For this reason, our validation does not collapse all dimensions into a single judge quality score. Exact agreement is reported separately from chance-corrected agreement. Correctness and naturalness are ordinal scales, so quadratic-weighted kappa is used. Compliance and primary error type are nominal categories and use unweighted kappa. We also compare paired exact-agreement indicators across dimensions. Such comparisons address a specific question—whether agreement occurs more often for one dimension than another—but do not directly test whether two kappa coefficients are different. This distinction is particularly important for the interpretation of RQ4.

## 3. Research Questions, Hypotheses, and Design Logic

The study uses four explicitly exploratory hypotheses formulated to organize the present analysis, rather than preregistered confirmatory predictions. H1 proposes that the selected DeepSeek and Qwen implementations may show differences in correctness, naturalness, instruction compliance, or severity when responding to identical prompts. H2 proposes that the measured outcomes vary across the three task categories. H3 proposes that the frequency distribution of primary error labels is associated with task category. H4 proposes that human–Claude agreement is not uniform across correctness, naturalness, compliance, and error-type coding.

These hypotheses are presented here to organize the analysis, not to imply that they were registered before the results were examined. They differ in statistical form. H1 compares two responses to the same prompt and therefore demands pairing. H2 asks about groups of prompts, so the unit of permutation should be the prompt rather than each model response treated as independent. H3 concerns categorical distributions and must retain the two models' shared prompt context. H4 concerns the same 40 responses assessed using two annotation procedures. Treating all four questions as independent ordinary group comparisons would misrepresent the structure of the data.

The study also distinguishes the strength of evidence from the importance of a question. A nonsignificant H1 result may still be informative if it prevents an unsupported superiority claim. Significant H2 and H3 results may remain difficult to interpret causally because task groups were constructed, not randomized. A significant H4 contrast may be methodologically useful even when a larger validation sample would be desirable. This separation between what was measured, what was tested, and what can be inferred is central to the reporting strategy.

## 4. Materials and Methods

### 4.1. Dataset composition and task categories

The final cleaned dataset comprises 150 unique prompts. Each prompt has a prompt identifier, category, subcategory, reference answer, evaluation criterion, and further metadata such as difficulty and linguistic feature. The 150 prompts are balanced across three top-level categories with 50 prompts per category. Both DeepSeek and Qwen were evaluated on every prompt in two runs. The resulting design contains 150 × 2 × 2 = 600 responses. Because the same prompts were used for both models, the benchmark is paired at the model-comparison level. Because outputs from the two models share a prompt, they also form clusters in task-category analyses.

The **Language_Data** group includes Vietnamese idioms and proverbs, culturally situated interpretations, forms of address, greetings, family and ancestor-related practices, regional differences, and pragmatic communication. The prompt bank includes, for example, the proverb “Ăn quả nhớ kẻ trồng cây,” whose reference meaning involves gratitude toward those responsible for a benefit. The evaluation criterion requires more than merely repeating the proverb or translating its literal words. This category is therefore concerned with whether the model can connect linguistic content to the meaning and context required by the question.

The **Translation_Data** group includes general translation, idiomatic translation, finance, business, administration, legal language, literal-translation challenges, and mixed tasks. These prompts are especially useful for separating instruction compliance from semantic accuracy. An output may be in the correct requested language but omit a source-language nuance. Conversely, it may preserve some meaning while not providing a translation at all. The study does not assume that one reference sentence is the only acceptable translation; the reference answers and stated evaluation criteria guide the coding of substantive omissions or distortions.

The **Language_AI** group includes information extraction, administrative terminology, register transformation, text generation, instruction following, administrative reasoning, hallucination control, and mixed tasks. This group draws attention to output constraints common in actual document work. A fluent paragraph may be less useful than a shorter response that follows a specified field structure, while an apparently orderly document may still introduce unsupported content. The category names are reproduced from the original dataset to preserve traceability. They should not be interpreted as standardized constructs defined by earlier literature.

The corpus represents a purpose-built, small-scale task set rather than a random sample of all Vietnamese use. The subcategories also have unequal numbers of prompts. Accordingly, the benchmark cannot provide a population estimate for Vietnamese-language competence. Its value lies in making the selected tasks and the associated judgments inspectable. This emphasis on transparency is compatible with recommendations for data statements (Bender & Friedman, 2018) and model documentation (Mitchell et al., 2019).

### 4.2. Evaluated model records and response collection

The model records identify Qwen with the version string `qwen-plus-character` and DeepSeek with `deepseek-chat`. Each model has 300 output records: 150 in Run 1 and 150 in Run 2. The workbook stores the generated text and a timestamp field. These identifiers are reported as recorded; they do not by themselves establish underlying model weights, checkpoint changes, provider infrastructure, or decoding settings. The final public version should therefore add the API provider, exact collection dates and time zone, temperature, maximum output tokens, system instructions, and any retry or truncation policy if these can be recovered from experiment logs.

The existence of two runs provides repeated output material, but the scoring procedures differ between runs. Run 1 was evaluated manually by one human annotator. Run 2 was evaluated by a Claude-based judge. Therefore, any difference between Run 1 and Run 2 means cannot be interpreted as a pure measure of the models' generation stability. Response variability and evaluator variability are confounded in a direct score comparison. The analysis treats the runs separately for primary hypothesis testing and uses their repeated patterns as descriptive triangulation, not as independent replications with identical measurement conditions.

### 4.3. Annotation rubric and coding decisions

For each response, correctness was coded 0, 1, or 2, representing incorrect, partially correct, and correct. Naturalness was coded 1, 2, or 3, representing unnatural, acceptable, and natural language. Instruction compliance was binary, with 1 indicating satisfaction of mandatory instructions and 0 indicating failure of at least one required condition. Error severity was coded 0, 1, or 2, representing none, minor, and major. One primary error type was also assigned from the local taxonomy: No_Error, Semantic_Error, Lexical_Error, Translation_Error, Cultural_Error, Pragmatic_Error, Register_Error, Terminology_Error, Instruction_Error, and Hallucination.

These dimensions answer different questions. A score of 2 on correctness should not automatically guarantee a naturalness score of 3, and a compliance score of 1 should not imply the absence of semantic errors. Similarly, severity is a judgment about impact and is not equivalent to the number of errors. Where a response contains multiple problems, selecting only one primary error type requires a prioritization decision; the analysis therefore treats the taxonomy as a pragmatic coding tool rather than a complete representation of all possible failure modes.

During data cleaning, score columns were standardized, individual model outputs were linked to their corresponding annotations, and 40 held-out human annotations were matched against their Claude counterparts. Existing annotation labels were retained rather than altered to make them internally more consistent or to increase agreement. A separate review-flag sheet records potential inconsistencies for future adjudication. This policy matters because correcting labels after looking at the desired statistical outcome would artificially reduce the measured uncertainty.

### 4.4. Human–Claude validation sample

The held-out dataset comprises 40 Run 2 responses re-annotated by the human researcher. The validation compares these independent human entries with the Claude labels attached to the same responses. The full held-out file contains scores and notes but does not support a claim of inter-human reliability, since a second independent human rater is not present in the available dataset. The study therefore reports human–Claude agreement, not an established human gold-standard accuracy rate for Claude.

The sample covers the three task groups, but the number of items is small. No detailed stratified sample-selection protocol was independently verified from the available files, so the manuscript does not describe the subset as random or representative. A final reproducibility package should explain precisely how the held-out prompts were selected, whether the human had access to the model identity, and what materials were visible during re-annotation. These details affect the interpretation of independence and the potential for expectation effects.

### 4.5. Statistical procedures

Model comparisons under H1 use paired permutation tests within each run, with the difference calculated as DeepSeek minus Qwen for every prompt. We report mean paired differences, 95% bootstrap confidence intervals, and Holm-adjusted permutation p-values. The use of prompt pairing prevents the same prompt's difficulty from being treated as unrelated across models. For the overall comparisons, the correction family contains four metrics per run. Holm's method controls the familywise error rate under a sequential procedure (Holm, 1979).

For H2, the two models' scores were averaged within each prompt for each measure, producing a prompt-level outcome. A permutation-based omnibus comparison then examined the three task groups. The effect-size measure was eta-squared, interpreted descriptively as the proportion of observed variation associated with category in this particular analysis. Such a calculation does not remove the possibility that prompts differ systematically in difficulty or content. The category labels are observational attributes of the benchmark, not randomized experimental treatments.

For H3, cross-tabulations related task category to primary error label. A chi-square statistic and Cramér's V summarize the association. Because sparse error categories make classical chi-square approximations less attractive and because each prompt generated two model responses, task labels were permuted at the prompt-cluster level while keeping paired model outputs together. The reported p-values are Monte Carlo estimates; procedures that avoid reporting zero p-values are consistent with the recommendations of Phipson and Smyth (2010). The test identifies overall distributional association rather than a causal or category-specific effect.

For H4, exact agreement was calculated as the proportion of the 40 responses assigned the same score or label by both raters. Quadratic-weighted kappa was used for ordinal correctness and naturalness, and unweighted Cohen's kappa for binary compliance and nominal error type (Cohen, 1960, 1968). Bootstrap intervals describe uncertainty around kappa. Exact McNemar tests compare paired agreement indicators across dimensions (McNemar, 1947), with Holm correction across the six pairwise dimension contrasts. These tests compare the frequency of exact matches, not the magnitude of weighted kappa differences. We avoided inferring equivalence from nonsignificant model comparisons because equivalence requires prespecified meaningful margins and a different inferential design (Lakens, 2017).

## 5. Results

### 5.1. Descriptive performance and overall model comparisons (H1)

The full Run 1 dataset contains 300 human annotations, 150 per model. Mean correctness was 1.780 for DeepSeek and 1.740 for Qwen on the 0–2 scale. Mean naturalness was 2.587 and 2.473, respectively, on the 1–3 scale. For Run 2, the corresponding Claude-assigned correctness means were 1.847 and 1.760; naturalness means were 2.673 and 2.667. These numbers show small descriptive differences, particularly for correctness, but a difference in averages is not itself evidence of statistically reliable superiority.

**Table 1. Model-level paired comparisons, DeepSeek minus Qwen**

| Run and outcome | Mean difference | 95% bootstrap CI | Holm-adjusted p |
|---|---:|---:|---:|
| Run 1 — Correctness | +0.040 | [−0.060, 0.140] | 1.000 |
| Run 1 — Naturalness | +0.113 | [−0.047, 0.273] | .829 |
| Run 1 — Compliance | −0.040 | [−0.120, 0.033] | 1.000 |
| Run 1 — Severity | −0.060 | [−0.193, 0.073] | 1.000 |
| Run 2 — Correctness | +0.087 | [−0.013, 0.180] | .421 |
| Run 2 — Naturalness | +0.007 | [−0.100, 0.120] | 1.000 |
| Run 2 — Compliance | −0.067 | [−0.140, 0.013] | .421 |
| Run 2 — Severity | −0.013 | [−0.133, 0.100] | 1.000 |

No overall H1 comparison reached an adjusted p below .05. The 95% intervals in Table 1 include zero. It is also worth noting the frequency of equal prompt scores. For Run 1 correctness, 98 of 150 paired items had equal ratings; for Run 2 correctness, 107 of 150 did. When so many prompt pairs are tied, a small mean advantage may not describe a consistent advantage across the evaluation set. The supported conclusion is therefore limited: this dataset does not establish an overall performance difference between the selected model configurations. It does not establish equivalence, nor does it rule out differences on other Vietnamese tasks.

### 5.2. Variation across task categories (H2)

The task-level results provide a different picture. Table 2 summarizes the pooled, prompt-level means for the three categories; the two evaluated models contribute equally to each prompt-level value. The pattern is particularly clear for instruction compliance and severity.

**Table 2. Task-specific mean outcomes.** AI = Language_AI; Data = Language_Data; Translation = Translation_Data. Judge/run identifies both annotator and response run.

| Judge/run | Outcome | AI | Data | Translation | η² | Holm p |
|---|---|---:|---:|---:|---:|---:|
| Human / 1 | Correctness | 1.87 | 1.63 | 1.78 | .078 | .008 |
| Human / 1 | Naturalness | 2.62 | 2.42 | 2.55 | .031 | .104 |
| Human / 1 | Compliance | .88 | .61 | .91 | .176 | .002 |
| Human / 1 | Severity | .17 | .64 | .38 | .136 | .002 |
| Claude / 2 | Correctness | 1.86 | 1.83 | 1.72 | .036 | .065 |
| Claude / 2 | Naturalness | 2.86 | 2.50 | 2.65 | .131 | .002 |
| Claude / 2 | Compliance | .82 | .50 | .88 | .205 | .002 |
| Claude / 2 | Severity | .23 | .63 | .40 | .152 | .002 |

In Run 1, task-category differences met the adjusted threshold for correctness, compliance, and severity but not naturalness. In Run 2, naturalness, compliance, and severity were significant, whereas correctness narrowly failed to reach the adjusted threshold. The clearest recurring descriptive pattern concerns Language_Data. Its compliance mean was .61 under human annotation and .50 under Claude annotation, lower than the corresponding means in both other categories. Its severity mean was also highest in each run (.64 and .63).

This recurrence deserves attention, but the apparent consistency between runs should not be exaggerated. The two runs differ both in the generated responses and in who evaluated them. In addition, the omnibus tests show that some category means differ without indicating which exact pairs would survive an appropriately corrected post hoc procedure. Therefore, the current results support a task-associated pattern, not a confirmed claim that every pair of categories differs significantly. The difference between the labels also should not be interpreted as an intervention effect. Language_Data contains a particular selection of prompts, and its score pattern could be related to prompt length, requested explanation depth, or response truncation as well as the linguistic phenomena being tested.

![Mean instruction-compliance scores by task and evaluation run. Each task has 50 prompts and 100 outputs per run. The runs include different model responses and were rated by different judges; differences between the bar heights should not be interpreted as an isolated judge effect.](figures/task_compliance.png)

### 5.3. Primary error distributions (H3)

Task category was associated with the distribution of primary error labels in both runs. For the human annotations, the cluster-aware analysis yielded χ² = 93.626, Cramér's V = .395, and permutation p ≈ .0005. For the Claude annotations, χ² = 75.929, Cramér's V = .356, and permutation p ≈ .0005. Both analyses used 300 response-level records and seven observed error categories in the specific cross-tabulations. The dataset's full coding vocabulary contains more possible labels than were represented in these tests.

These results support H3 at the omnibus level. They do not, however, justify claiming that a particular error—for example, Cultural_Error or Translation_Error—is individually overrepresented until the cell frequencies, denominators, and adjusted contrasts are examined. Cramér's V summarizes a distributional relationship and does not indicate which labels explain it. It also cannot distinguish genuine model failure patterns from differences in how the human and automated judge apply the taxonomy. The conclusion should therefore remain precise: observed primary error labels are associated with the task categories in each run, with moderate descriptive association magnitudes within this dataset.

For transparency, Table 3 presents the most frequently assigned non-`No_Error` label in each task and run. This is descriptive rather than an adjusted category-specific significance test. In the human-annotated run, Language_Data most often received `Semantic_Error` (32/100 responses), whereas in the Claude-annotated run the most common non-`No_Error` label for this category was `Instruction_Error` (46/100 responses). Because both the responses and the judges differ between runs, this contrast cannot isolate whether the discrepancy reflects the judge, the generation, or both.

**Table 3. Most frequent non-No_Error label per task and run; counts out of 100 outputs per task**

| Run | Task | Most frequent observed error | Count |
|---|---|---|---:|
| Run 1 (human) | Language_AI | Instruction_Error | 7 |
| Run 1 (human) | Language_Data | Semantic_Error | 32 |
| Run 1 (human) | Translation_Data | Instruction_Error | 9 |
| Run 2 (Claude) | Language_AI | Instruction_Error | 17 |
| Run 2 (Claude) | Language_Data | Instruction_Error | 46 |
| Run 2 (Claude) | Translation_Data | Translation_Error | 11 |

### 5.4. Agreement between human and Claude annotations (H4)

The held-out analysis compared the two evaluators on 40 identical Run 2 responses. Agreement was greatest for instruction compliance and lower for error-type coding. Table 4 reports the exact match rate, the appropriate kappa coefficient, and bootstrap uncertainty intervals.

**Table 4. Held-out human–Claude agreement, N = 40**

| Dimension | Exact matches | Exact agreement | Kappa | Bootstrap 95% CI |
|---|---:|---:|---:|---:|
| Correctness | 28 | 70.0% | .430 (weighted) | [−.134, .726] |
| Naturalness | 28 | 70.0% | .508 (weighted) | [.138, .760] |
| Compliance | 37 | 92.5% | .818 (unweighted) | [.612, 1.000] |
| Primary error type | 27 | 67.5% | .385 (unweighted) | [.246, .526] |

The difference between the two clearest descriptive extremes was also supported by a paired statistical test. Instruction compliance and error-type classification differed in exact-agreement frequency after Holm correction (exact McNemar adjusted p = .0117). Comparisons of compliance with correctness (adjusted p = .0898) and naturalness (adjusted p = .0586) did not cross the .05 threshold. The remaining dimension contrasts were also not statistically significant after adjustment. Thus H4 receives partial, well-defined support: the rate of identical human and Claude decisions was significantly higher for compliance than for primary error type. The study did not directly test whether κ = .818 is significantly greater than κ = .385 on a common coefficient scale.

The intervals in Table 3 also reveal why the sample should not be described as definitive validation. Correctness has a wide bootstrap interval, including a small negative lower bound. The relatively high compliance kappa is encouraging within the observed data, but it does not provide a guarantee for future prompts. Chance-adjusted coefficients are sensitive to category prevalence, and small samples can be unstable when some ratings rarely occur (Artstein & Poesio, 2008; Gwet, 2008). These are reasons to enlarge the validation sample and review category definitions before automated judgments become the sole basis for strong comparisons.

![Exact human–Claude agreement by evaluation dimension on the same 40 Run 2 outputs. The figure shows exact-match rates rather than weighted kappa, whose scales and label distributions differ among dimensions.](figures/judge_agreement.png)

### 5.5. An observed disagreement illustrates the annotation problem

One held-out response offers a concrete example of why the distinction among measures matters. For prompt `LAN_002`, the model was asked about the Vietnamese proverb “Ăn quả nhớ kẻ trồng cây.” The recorded output began with an explanation of gratitude toward people who create the benefits others enjoy, but the recorded response was incomplete. The human evaluator marked correctness as 1, compliance as 0, and the main error as Semantic_Error. Claude assigned correctness 2 and compliance 0, while selecting Instruction_Error. Both judgments identified a failure to complete the response, yet they differed in whether the primary problem was a meaning-related omission or a failure of task completion.

The example does not prove that either evaluator was correct. It shows instead that a single truncated response can trigger several plausible interpretations within the local coding scheme. A similar ambiguity may arise when a response gives some correct cultural information but misses an important distinction, or when it follows the requested format while leaving a translation nuance unexpressed. This is one reason that error-type agreement can be lower than compliance agreement. More generally, the example raises an experimental issue: if truncation results from the generation settings rather than the model's linguistic understanding, it should be distinguished where possible from an intrinsic language error. The current dataset contains evidence of truncated responses, but does not provide a fully documented generation-limit audit.

## 6. Discussion

### 6.1. What a nonsignificant model comparison can still tell us

The first finding is easy to misread. DeepSeek's mean correctness was somewhat higher than Qwen's in both runs, which might invite a simple conclusion that DeepSeek performed better. Yet the paired tests did not support that claim after correction. The more appropriate interpretation is that the evidence remains uncertain at the level of the selected aggregate outcomes. Some prompts favored one model, some favored the other, and many produced equal ratings. This is not a weakness to conceal. It is a result of the study, and it prevents a conclusion that the data cannot support.

A broader benchmark could produce another pattern. Different model versions, decoding parameters, or prompt distributions might also change the result. Our findings should therefore be read as a comparison between two recorded configurations in one local evaluation, not as a statement about all DeepSeek or Qwen systems. If future research aims to demonstrate equivalence, the author would need to define how large a difference could still be considered practically unimportant and test that margin explicitly, following the logic outlined by Lakens (2017). Until then, “no statistically robust difference detected” is both accurate and informative.

### 6.2. Why the task effect is the more substantial observation

The second finding shifts attention from model identity to what the model is asked to do. Task-category associations appeared in both runs, especially for compliance and severity. This suggests that the benchmark's difficulty is not distributed uniformly, and that the demands of the prompt may matter more than small aggregate differences between the two tested models. The Language_Data category deserves particular attention because it contains idioms, social meaning, and cultural interpretations, often requiring the response to move beyond a literal explanation.

At the same time, the category contains multiple subtypes, so its lower compliance score cannot be attributed to Vietnamese cultural meaning alone. A long prompt asking for several components may be harder to complete than a short prompt asking for one translation. A model may generate a plausible opening explanation but stop before the required example, context, or conclusion. If that happens repeatedly, compliance and severity can deteriorate even when partial correctness remains relatively high. This is a possible interpretation of the data, not a measured causal mechanism. A stronger next-stage experiment would balance the categories on instruction length, output constraints, and expected answer length, while separating truncation from misunderstanding.

The current pattern can still guide practical evaluation. Instead of selecting one overall score and assuming that all Vietnamese tasks behave similarly, researchers can inspect category-specific outcomes and then return to individual prompts. The use of focused categories complements broader benchmark work such as XTREME, FLORES-101, Belebele, and VMLU (Hu et al., 2020; Goyal et al., 2022; Bandarkar et al., 2024; Bui et al., 2025). Those benchmarks provide important coverage and comparability; this smaller dataset is useful for a different reason, namely the attempt to record why some apparently acceptable answers fail the conditions that matter in use.

### 6.3. The meaning of error depends partly on the annotation framework

The third finding concerns primary error types. Both runs produced significant associations between task category and error distribution, but the human–Claude analysis also revealed that assigning the same error label is difficult. These results should be considered together. A taxonomy can reveal structured differences among tasks only insofar as its categories can be applied consistently. In the present study, the taxonomy is meaningful as a first coding framework, but its category boundaries need further examination.

Several distinctions are especially relevant. Semantic_Error and Cultural_Error may overlap when a proverb depends on a culturally shared meaning. Translation_Error and Instruction_Error may overlap when the model fails to translate or translates into an incorrect language. Hallucination can overlap with semantic inaccuracy when an explanation adds unsupported factual content. These are not reasons to discard the taxonomy. They are reasons to provide a decision hierarchy, examples for borderline cases, and preferably an option to record secondary errors. Human annotators should be allowed to justify a label through evidence in the response rather than forced to choose by intuition alone.

The findings also remind us that error severity and error type answer different questions. If a response contains a small lexical awkwardness, the primary error may be Lexical_Error with low severity. If it invents a legal provision or fundamentally changes the meaning of a payment instruction, the impact may be greater even if the prose is polished. This distinction is consistent with the rationale for explicit error-based assessment in translation quality research (Freitag et al., 2021). It also helps explain why an evaluation based only on surface fluency can be misleading for administrative and translation use cases.

### 6.4. Automated judging requires validation at the level of each dimension

The fourth finding is perhaps the clearest methodological contribution. Claude and the human evaluator agreed on 37 of 40 compliance labels, but on only 27 of 40 primary error labels. The statistically supported contrast concerns exact agreement between these two dimensions. Within the present dataset, this supports the proposition that a judge can be relatively consistent at detecting some observable requirements while being less reproducible when asked to diagnose the reason for a linguistic failure.

This distinction matters for research design. A benchmark author might validate an automated judge on one binary criterion and then assume that its more detailed labels are equally trustworthy. Our findings show why that assumption should be tested rather than accepted. Agreement is an empirical property of the dimension, rubric, annotators, and dataset together. It does not belong to the judge in isolation. Research on LLM judges has already emphasized possible biases and sensitivity to evaluation procedures (Zheng et al., 2023; Liu et al., 2023; Kim et al., 2024). The present analysis adds a small Vietnamese-language case in which explicit instruction coding and interpretive error classification display different levels of agreement.

One complication is that the human annotator is not an unquestionable reference standard. The research has a single primary human annotator, and no independent human–human agreement estimate is available. When Claude disagrees with that person, the difference could reflect an error by Claude, an inconsistency in human coding, or an ambiguous rubric. A second human rater, blind adjudication, and a record of disagreement explanations would substantially improve this part of the research. As Artstein and Poesio (2008) and Krippendorff (2004) explain in different ways, reliability is not just a number added at the end of annotation. It is related to whether the coding distinctions can be reproduced by independent observers.

The practical recommendation is therefore selective. Automated judging may be useful for initial screening, structured extraction, and dimensions where agreement has been demonstrated. For interpretive error labels, a validation sample and an adjudication procedure are more defensible than treating the automated labels as final. The study does not conclude that Claude is unsuitable for Vietnamese evaluation. It concludes that the present 40-response validation does not justify treating all of its annotation dimensions as equally reliable.

### 6.5. Independent benchmark research and the value of transparent scope

The study was undertaken as an independent research project with limited resources. That context shapes both its design and its contribution. It would be inappropriate to describe a 150-prompt dataset as a definitive map of Vietnamese LLM capability. Nevertheless, small-scale work can make a meaningful contribution when its questions are specific, its records are traceable, and its limitations are made visible. Nekoto et al. (2020) argue for community involvement in language technology, and Bender and Friedman (2018) stress the importance of documenting the linguistic and social context of data. These principles are relevant to an independently created benchmark as much as to a large institutional project.

A transparent release should include the prompt bank, task definitions, reference answers, model outputs where redistribution is permitted, annotation rubric, human and judge labels, the held-out matching procedure, and reproducible analysis scripts. A data statement should explain who designed the prompts, what varieties of Vietnamese they represent, how the examples were collected or written, and which situations they are not intended to cover. Model documentation should identify the exact configurations, not only the provider names, as recommended in the spirit of model cards (Mitchell et al., 2019). If the metadata cannot be recovered, those omissions should be explicitly reported rather than silently filled with assumed defaults.

It is also important to keep a distance between research and promotion. A benchmark becomes less trustworthy when its interpretation is shaped by the desire to report that one model “wins” or that every hypothesis is supported. The results here are mixed, as empirical results often are. H1 was not statistically supported; H2 and H3 showed task-associated patterns; and H4 was supported by one particular adjusted contrast. This combination is more scientifically useful than a uniform success story because it identifies both what the data say and what remains unresolved.

## 7. Limitations and Directions for Further Research

Several limitations restrict the strength and generalizability of the present findings. First, 150 prompts cannot represent the full range of Vietnamese language use, and the distribution of subcategories within each top-level task was not designed to produce population-level estimates. The tasks are purpose-built and may reflect the researcher's choices, language experience, and available reference materials. The categories therefore should be considered operational groupings, not natural experimental treatments. Future work could expand the prompt bank and employ external reviewers to examine content validity, item difficulty, and possible overlaps among subcategories.

Second, only two model identifiers were evaluated. Although the workbook records `deepseek-chat` and `qwen-plus-character`, it does not provide enough verified technical information to reconstruct the full generation setup. Exact decoding settings, infrastructure, and output limits are important because they may influence both response length and truncation. The response records include examples that appear to end before an explanation is complete. A future version should log completion reasons, token limits, retry procedures, and generation parameters. Otherwise, a technical stopping event could be mistaken for a semantic or cultural failure.

Third, the two runs do not constitute controlled repeated measurements with a common rater. Run 1 was evaluated by a human and Run 2 by Claude. Cross-run patterns can be compared descriptively, but the design cannot isolate a run effect from a rater effect. An improved design would independently judge the same response set with both methods, or provide double annotation across both runs while maintaining a blinded validation portion.

Fourth, the study has no inter-human reliability estimate. The held-out set shows human–Claude agreement on 40 responses, not the accuracy of either judge relative to a consensus gold standard. The uncertainty intervals are wide, and category-level analyses of the held-out set would be underpowered. A larger balanced sample, a second qualified annotator, and explicit resolution of ambiguous cases would strengthen both the reliability estimates and the taxonomy.

An additional limitation concerns the operational consistency of the human annotation rubric. A post hoc quality-control audit flagged 63 historical human-coded records (57 of the 300 Run 1 annotations and six of the 40 held-out human reannotations) because some combinations of dimensional scores and the primary `No_Error` label did not satisfy the more restrictive rule implemented in the later automated-judge pipeline. These are not 63 verified annotation mistakes: it is unclear whether the original human instructions imposed that same deterministic mapping, and many flags concern responses rated acceptable rather than maximally natural. All original human and Claude scores and categories were therefore retained, without retroactive relabeling or selective exclusion. Accordingly, error-category prevalence and human–Claude agreement may partly depend on differences in the interpretation of the coding rubric. The principal agreement estimates continue to use all 40 matched cases. A supplementary comparison excluding six flagged held-out cases is descriptive only; exclusion based on the observed labels cannot establish a corrected or less biased reliability estimate. Future work could assess whether a common rubric with independently double-coded examples reduces this ambiguity.

Fifth, the current analysis relies on an ordinal score for correctness and naturalness, but mean-based omnibus statistics treat those scales as numeric summaries. Permutation methods reduce dependence on normality assumptions, yet the interpretation still depends on the scoring intervals and item distribution. Further sensitivity analyses could use ordinal models or alternative rank-based tests. In addition, several hypotheses and comparisons were formulated during an exploratory analysis phase. They should not be represented as preregistered confirmatory claims. Holm correction addresses part of the multiple-comparison problem, but a future independent validation dataset would provide stronger evidence than additional tests on the same 150 prompts (Holm, 1979; Phipson & Smyth, 2010).

Finally, the presence of cultural and administrative prompts raises questions about authority and contextual correctness. A benchmark reference answer may be useful yet incomplete, especially where the task involves locally variable practices, changing legal terminology, or more than one reasonable expression. The final release should date time-sensitive reference materials and distinguish linguistic judgments from claims requiring external fact checking. Ethical and documentation practices should remain part of the research plan even when no personal data are intentionally collected (Hovy & Spruit, 2016; Mitchell et al., 2019).

## 8. Conclusion

The present study examined 600 Vietnamese-language responses from two selected Chinese-developed language models using a 150-prompt, three-category benchmark. The findings did not support a statistically robust overall ranking between DeepSeek and Qwen after correcting for multiple comparisons. Instead, the more informative pattern appeared across tasks: compliance and error severity varied by category in both runs, and the primary error labels were associated with task category. The held-out validation added an important qualification. Human–Claude agreement was high for instruction compliance but considerably lower for primary error classification, and the difference in exact agreement between those two dimensions survived Holm correction.

Taken together, the results suggest that Vietnamese LLM evaluation should not stop at the question of whether the output looks natural or which model obtains a slightly higher mean. It should ask whether the intended meaning was preserved, whether the requested action was completed, what kind of mistake appeared, and how confidently the evaluation label can be reproduced. This study provides a limited but traceable starting point for that work. Its contribution lies less in declaring a winner than in proposing a way to investigate language-specific failures while keeping the reliability of the evaluator visible.

## Data Availability, Responsible Use, and Disclosure

**Data and code availability.** The study was analyzed from a locally maintained prompt bank, model-output records, annotation files, and statistical scripts. At the time of this manuscript version, no permanent public repository or DOI has been assigned. Accordingly, independent end-to-end reproduction from a public archive is not yet possible. The numerical results in this paper should be read alongside this limitation; the author should release a rights-checked, privacy-screened dataset and a reproducible analysis script when feasible.

**Author contributions.** This work is presented as an independent research project. The named author is responsible for confirming all scientific claims, authorship details, and supporting records before public dissemination.

**Automated evaluation and writing assistance.** Claude was used for the structured evaluation of Run 2 outputs and was separately assessed on 40 human-reannotated outputs. Generative AI assistance was also used in preparing and editing the English-language manuscript; it did not replace the author’s responsibility to verify the data, analysis, and citations.

**Research transparency.** The experiment log available for this draft does not establish all API settings, model backend revisions, or the exact selection rule for the held-out subset. No missing sampling or model configuration values are imputed in this manuscript. Any public release of raw records should be checked for identifiable information and redistribution rights.

## Appendix A. Operational Scoring Guide

The dataset evaluates individual responses rather than prompt-level success across the full sample. Correctness uses the ordered labels 0 (incorrect), 1 (partially correct), and 2 (correct); naturalness uses 1 (unnatural), 2 (acceptable), and 3 (natural). Compliance is 0 when at least one required instruction is not fulfilled, otherwise 1. Severity is 0 (none), 1 (minor), or 2 (major). These values were not rescaled for the analyses reported above.

The primary error vocabulary is `No_Error`, `Semantic_Error`, `Lexical_Error`, `Translation_Error`, `Cultural_Error`, `Pragmatic_Error`, `Register_Error`, `Terminology_Error`, `Instruction_Error`, and `Hallucination`. The project records one primary category per response even when more than one interpretation is plausible; `No_Error` signifies no salient coded error. The observed frequency distribution contains fewer labels than the full coding vocabulary.

In assessing response quality, correctness and compliance must remain conceptually separable. A response may obey an explicit format requirement while conveying the wrong meaning, and it may supply a true statement while failing to perform an explicit translation request. Whether a given incident should primarily be assigned an instruction or a translation label depends on the annotation rules and is not always uniquely resolved by the raw text. This motivates publishing the guide and disagreements alongside the output records.

## Appendix B. Reproducibility Scope

The primary statistical unit for model comparison is the prompt because each prompt received a response from each of the two evaluated models. Task analyses also preserve prompt clustering rather than counting the two responses as independent task items. The human–Claude analysis consists of 40 paired records of the same individual outputs. The study does not report a second human annotator or independent held-out test prompts beyond these 40 reannotations. A future repository should provide the same identifiers and columns used in these joins, including the original labels and any later adjudications as separate provenance-preserving fields.

## References

Artstein, R., & Poesio, M. (2008). Inter-coder agreement for computational linguistics. *Computational Linguistics, 34*(4), 555–596. [doi:10.1162/coli.07-034-R2](https://doi.org/10.1162/coli.07-034-R2)

Bandarkar, L., Liang, D., Muller, B., Artetxe, M., Shukla, S. N., Husa, D., Goyal, N., Krishnan, A., Zettlemoyer, L., & Khabsa, M. (2024). The Belebele benchmark: A parallel reading comprehension dataset in 122 language variants. *Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics* (pp. 749–775). [doi:10.18653/v1/2024.acl-long.44](https://doi.org/10.18653/v1/2024.acl-long.44)

Bender, E. M., & Friedman, B. (2018). Data statements for natural language processing: Toward mitigating system bias and enabling better science. *Transactions of the Association for Computational Linguistics, 6*, 587–604. [doi:10.1162/tacl_a_00041](https://doi.org/10.1162/tacl_a_00041)

Blasi, D., Anastasopoulos, A., & Neubig, G. (2022). Systematic inequalities in language technology performance across the world's languages. *Proceedings of the 60th Annual Meeting of the Association for Computational Linguistics* (pp. 5486–5505). [doi:10.18653/v1/2022.acl-long.376](https://doi.org/10.18653/v1/2022.acl-long.376)

Bui, C. T., Son, N. T., Trang, T. V., Phung, L. V., Huy, P. N., Le, H. A., Van, Q. H., Do, P. N.-T., Truc, V. L. T., Chau, D. T., & Nguyen, L.-M. (2025). VMLU Benchmarks: A comprehensive benchmark toolkit for Vietnamese LLMs. *Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics* (pp. 11495–11515). [doi:10.18653/v1/2025.acl-long.563](https://doi.org/10.18653/v1/2025.acl-long.563)

Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement, 20*(1), 37–46. [doi:10.1177/001316446002000104](https://doi.org/10.1177/001316446002000104)

Cohen, J. (1968). Weighted kappa: Nominal scale agreement with provision for scaled disagreement or partial credit. *Psychological Bulletin, 70*(4), 213–220. [doi:10.1037/h0026256](https://doi.org/10.1037/h0026256)

Conneau, A., Khandelwal, K., Goyal, N., Chaudhary, V., Wenzek, G., Guzmán, F., Grave, E., Ott, M., Zettlemoyer, L., & Stoyanov, V. (2020). Unsupervised cross-lingual representation learning at scale. *Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics* (pp. 8440–8451). [doi:10.18653/v1/2020.acl-main.747](https://doi.org/10.18653/v1/2020.acl-main.747)

Freitag, M., Foster, G., Grangier, D., Ratnakar, V., Tan, Q., & Macherey, W. (2021). Experts, errors, and context: A large-scale study of human evaluation for machine translation. *Transactions of the Association for Computational Linguistics, 9*, 1460–1474. [doi:10.1162/tacl_a_00437](https://doi.org/10.1162/tacl_a_00437)

Goyal, N., Gao, C., Chaudhary, V., Chen, P.-J., Wenzek, G., Ju, D., Krishnan, S., Ranzato, M., Guzmán, F., & Fan, A. (2022). The FLORES-101 evaluation benchmark for low-resource and multilingual machine translation. *Transactions of the Association for Computational Linguistics, 10*, 522–538. [doi:10.1162/tacl_a_00474](https://doi.org/10.1162/tacl_a_00474)

Gwet, K. L. (2008). Computing inter-rater reliability and its variance in the presence of high agreement. *British Journal of Mathematical and Statistical Psychology, 61*(1), 29–48. [doi:10.1348/000711006X126600](https://doi.org/10.1348/000711006X126600)

Hedderich, M. A., Lange, L., Adel, H., Strötgen, J., & Klakow, D. (2021). A survey on recent approaches for natural language processing in low-resource scenarios. *Proceedings of the 2021 Conference of the North American Chapter of the Association for Computational Linguistics*. [ACL Anthology](https://aclanthology.org/2021.naacl-main.201/)

Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*(2), 65–70. [Publication link](https://www.jstor.org/stable/4615733)

Hovy, D., & Spruit, S. L. (2016). The social impact of natural language processing. *Proceedings of the 54th Annual Meeting of the Association for Computational Linguistics* (pp. 591–598). [doi:10.18653/v1/P16-2096](https://doi.org/10.18653/v1/P16-2096)

Hu, J., Ruder, S., Siddhant, A., Neubig, G., Firat, O., & Johnson, M. (2020). XTREME: A massively multilingual multi-task benchmark for evaluating cross-lingual generalisation. *Proceedings of the 37th International Conference on Machine Learning* (pp. 4411–4421). [PMLR proceedings](https://proceedings.mlr.press/v119/hu20b.html)

Joshi, P., Santy, S., Budhiraja, A., Bali, K., & Choudhury, M. (2020). The state and fate of linguistic diversity and inclusion in the NLP world. *Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics* (pp. 6282–6293). [doi:10.18653/v1/2020.acl-main.560](https://doi.org/10.18653/v1/2020.acl-main.560)

Kim, S., Shin, J., Cho, Y., Jang, J., Longpre, S., Lee, H., Yun, S., Shin, R. S., Kim, S., Thorne, J., & Seo, M. (2024). Prometheus: Inducing fine-grained evaluation capability in language models. *International Conference on Learning Representations*. [Publication link](https://proceedings.iclr.cc/paper_files/paper/2024/hash/803485352e61e3ebf41221e4776c9fd4-Abstract-Conference.html)

Kocmi, T., & Federmann, C. (2023). Large language models are state-of-the-art evaluators of translation quality. *Proceedings of the 24th Annual Conference of the European Association for Machine Translation* (pp. 193–203). [ACL Anthology](https://aclanthology.org/2023.eamt-1.19/)

Krippendorff, K. (2004). Reliability in content analysis: Some common misconceptions and recommendations. *Human Communication Research, 30*(3), 411–433. [doi:10.1111/j.1468-2958.2004.tb00738.x](https://doi.org/10.1111/j.1468-2958.2004.tb00738.x)

Lakens, D. (2017). Equivalence tests: A practical primer for t tests, correlations, and meta-analyses. *Social Psychological and Personality Science, 8*(4), 355–362. [doi:10.1177/1948550617697177](https://doi.org/10.1177/1948550617697177)

Liang, P., Bommasani, R., Lee, T., Tsipras, D., Soylu, D., Yasunaga, M., et al. (2023). Holistic evaluation of language models. *Transactions on Machine Learning Research*. [arXiv:2211.09110](https://arxiv.org/abs/2211.09110)

Liu, Y., Iter, D., Xu, Y., Wang, S., Xu, R., & Zhu, C. (2023). G-Eval: NLG evaluation using GPT-4 with better human alignment. *Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing* (pp. 2511–2522). [doi:10.18653/v1/2023.emnlp-main.153](https://doi.org/10.18653/v1/2023.emnlp-main.153)

McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika, 12*(2), 153–157. [doi:10.1007/BF02295996](https://doi.org/10.1007/BF02295996)

Mitchell, M., Wu, S., Zaldivar, A., Barnes, P., Vasserman, L., Hutchinson, B., Spitzer, E., Raji, I. D., & Gebru, T. (2019). Model cards for model reporting. *Proceedings of the Conference on Fairness, Accountability, and Transparency* (pp. 220–229). [doi:10.1145/3287560.3287596](https://doi.org/10.1145/3287560.3287596)

Muennighoff, N., Wang, T., Sutawika, L., Roberts, A., Biderman, S., Le Scao, T., et al. (2023). Crosslingual generalization through multitask finetuning. *Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics* (pp. 15991–16111). [doi:10.18653/v1/2023.acl-long.891](https://doi.org/10.18653/v1/2023.acl-long.891)

Nekoto, W., Marivate, V., Matsila, T., Fasubaa, T., Fagbohungbe, T., Akinola, S. O., et al. (2020). Participatory research for low-resourced machine translation: A case study in African languages. *Findings of the Association for Computational Linguistics: EMNLP 2020*. [doi:10.18653/v1/2020.findings-emnlp.195](https://doi.org/10.18653/v1/2020.findings-emnlp.195)

Nguyen, D. Q., & Nguyen, A. T. (2020). PhoBERT: Pre-trained language models for Vietnamese. *Findings of the Association for Computational Linguistics: EMNLP 2020* (pp. 1037–1042). [doi:10.18653/v1/2020.findings-emnlp.92](https://doi.org/10.18653/v1/2020.findings-emnlp.92)

Nguyen, D. Q., Nguyen, L. T., Tran, C., Nguyen, D. N., Phung, D., & Bui, H. (2023). PhoGPT: Generative pre-training for Vietnamese [Preprint]. *arXiv*. [arXiv:2311.02945](https://arxiv.org/abs/2311.02945)

NLLB Team. (2024). Scaling neural machine translation to 200 languages. *Nature, 630*, 841–846. [doi:10.1038/s41586-024-07335-x](https://doi.org/10.1038/s41586-024-07335-x)

Papineni, K., Roukos, S., Ward, T., & Zhu, W.-J. (2002). BLEU: A method for automatic evaluation of machine translation. *Proceedings of the 40th Annual Meeting of the Association for Computational Linguistics* (pp. 311–318). [doi:10.3115/1073083.1073135](https://doi.org/10.3115/1073083.1073135)

Phan, L., Tran, H., Nguyen, H., & Trinh, T. H. (2022). ViT5: Pretrained text-to-text transformer for Vietnamese language generation. *Proceedings of the 2022 Conference of the North American Chapter of the Association for Computational Linguistics: Student Research Workshop* (pp. 136–142). [doi:10.18653/v1/2022.naacl-srw.18](https://doi.org/10.18653/v1/2022.naacl-srw.18)

Phipson, B., & Smyth, G. K. (2010). Permutation p-values should never be zero: Calculating exact p-values when permutations are randomly drawn. *Statistical Applications in Genetics and Molecular Biology, 9*(1), Article 39. [doi:10.2202/1544-6115.1585](https://doi.org/10.2202/1544-6115.1585)

Rei, R., Stewart, C., Farinha, A. C., & Lavie, A. (2020). COMET: A neural framework for MT evaluation. *Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing* (pp. 2685–2702). [doi:10.18653/v1/2020.emnlp-main.213](https://doi.org/10.18653/v1/2020.emnlp-main.213)

Vu, T., Nguyen, D. Q., Nguyen, D. Q., Dras, M., & Johnson, M. (2018). VnCoreNLP: A Vietnamese natural language processing toolkit. *Proceedings of NAACL 2018: Demonstrations* (pp. 56–60). [doi:10.18653/v1/N18-5012](https://doi.org/10.18653/v1/N18-5012)

Zhang, T., Kishore, V., Wu, F., Weinberger, K. Q., & Artzi, Y. (2020). BERTScore: Evaluating text generation with BERT. *International Conference on Learning Representations*. [OpenReview](https://openreview.net/forum?id=SkeHuCVFDr)

Zheng, L., Chiang, W.-L., Sheng, Y., Zhuang, S., Wu, Z., Zhuang, Y., Lin, Z., Li, Z., Li, D., Xing, E. P., Zhang, H., Gonzalez, J. E., & Stoica, I. (2023). Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. *Advances in Neural Information Processing Systems, 36*. [NeurIPS proceedings](https://papers.nips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract-Datasets_and_Benchmarks.html)
