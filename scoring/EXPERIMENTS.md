# Experiment Overview

All six experiments are scored on sentences of grammar rules whose example
sentences are not published, so a method cannot have seen a worked example of
the rule it is tested on. Each test sentence is used in one experiment and one
direction only, and a rule that is named in the gold-rule experiments is tested
in one direction only.

## rule_application_za2zh

Can the system translate Zhuang into Chinese when it is told which grammar
rule the sentence needs? Isolates how well grammar knowledge is *used*, apart
from finding it. Baselines: the lexicon alone, and the rule in its plain
textual form.

## rule_application_zh2za

The same question when generating Zhuang, the direction where the paper finds
applying grammar hardest, and where producing the right affix or word order is
most visible in the output.

## rule_retrieval_za2zh

Can the system find, in the grammar book, the rule a Zhuang sentence needs?
The paper identifies this as the main bottleneck of grammar-book translation.
Three metrics measure both sides: finding the required rule (recall) and not
selecting large parts of the book to do so (selection F1, number of rules
selected). Selecting every rule reaches full recall and is penalised by the
other two.

## rule_retrieval_zh2za

The same rule-finding ability for Chinese source sentences, which must be
judged by what their Zhuang translation will need.

## end_to_end_pipeline_za2zh

Translation of Zhuang into Chinese with no rule given: the system has to
select what it needs from the grammar book and use it. This measures the
practical claim, that grammar-book knowledge improves translation when nothing
is handed over, and it rewards rule selection only to the extent that it
helps the translation. Baselines include putting the whole book into the
prompt and using no rule at all.

## end_to_end_pipeline_zh2za

The same end-to-end measurement when translating into Zhuang.
