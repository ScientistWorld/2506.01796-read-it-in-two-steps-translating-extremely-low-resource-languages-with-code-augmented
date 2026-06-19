# Experiment Overview

## rule_application_za2zh

Tests whether the system can translate Zhuang sentences into Chinese on the
released ZHUANGRULES test set when given the same lexical information and
example context as the paper's rule-application benchmark. This experiment
measures the benefit side of the paper's claim in the Zhuang-to-Chinese
direction and compares the reproduced system against weaker information
conditions.

## rule_application_zh2za

Tests whether the system can translate Chinese sentences into Zhuang on the
released ZHUANGRULES test set under the corresponding reverse-direction
benchmark. This direction is important because the paper reports that applying
language knowledge is harder when generating the extremely low-resource
language, so improvements here are a stronger test of task success.

## rule_retrieval_za2zh

Tests whether the system can identify the grammar rule needed for a
Zhuang-to-Chinese test item without being given the answer directly. This
experiment measures whether better translation quality is supported by the
upstream selection stage rather than only by an oracle rule setting.

## rule_retrieval_zh2za

Tests the same rule-selection ability in the Chinese-to-Zhuang direction. This
is a constraint on the end-to-end claim: a system should improve translation by
finding the right linguistic information, not by depending on gold rules.

## end_to_end_pipeline_za2zh

Tests whether selected grammar information improves Zhuang-to-Chinese
translation when the system must use its own retrieved rules. This closes the
loop between selecting linguistic knowledge and using it for translation.

## end_to_end_pipeline_zh2za

Tests the retrieved-rule translation loop in the Chinese-to-Zhuang direction.
This is the strictest scored setting because the system must both select useful
grammar information and generate the extremely low-resource language.
