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
