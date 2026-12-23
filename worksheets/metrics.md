---
title: 検査の線をどこに引くか
---

::: lead
乳腺の腫瘍 100 件から取った**細胞の核の大きさ**（半径）を測った。大きいほうを悪性と判定する。
● 悪性（32 件）　○ 良性（68 件）
:::

{{tumor_bars}}

::: {.full .write-low .first}
{{tumor_table}}
:::

## 問1　3 つの指標を計算する

上の表の空いているマス（線 12、14、16）を埋めよ。小数第 2 位まで。

$$\text{Accuracy}=\frac{TP+TN}{100}\qquad \text{Precision}=\frac{TP}{TP+FP}\qquad \text{Recall}=\frac{TP}{TP+FN}$$

## 問2　間違いの重さから線を選ぶ

見逃し（FN）1 件を、誤報（FP）何件分の重さとみなすかで、良い線は変わる。
合計 ＝ FN × 重さ ＋ FP を計算し、いちばん小さい線に○をつけよ。（分担してよい）

::: {.full .write-low .first}
{{tumor_cost}}
:::

## 問3　自分で重さを決める

「精密検査に進む人を選ぶ、最初の検査」だとする。見逃し 1 件は誤報何件分か。自分の考えで決めよ。

重さ [ ]{.blank}　　選んだ線 [ ]{.blank}　　理由

::: source
データ：Breast Cancer Wisconsin (Diagnostic)（Wolberg, Mangasarian, Street, Street, UCI Machine Learning Repository, CC BY 4.0）から無作為に 100 件
:::
