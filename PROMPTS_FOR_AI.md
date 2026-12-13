# Copy-ready AI prompts (learn and debug; never let an AI invent counts or regression results)

## 1 - Explain code line by line
Act as my Python tutor. Explain the following code line by line. For each line, explain what it does, why it is needed, what each variable means, and what output I should expect. Assume I am a beginner. Do not skip important details.

My code:
[PASTE CODE]

## 2 - Debug an error
Act as a Python developer who specializes in Windows, VS Code, and Jupyter. Diagnose my error. Identify the exact cause, provide the smallest corrected code change, explain why it works, and tell me how to verify the fix. Do not rewrite unrelated parts.

Error:
[PASTE FULL ERROR]

Relevant code:
[PASTE CODE]

## 3 - Validate the dataset and variables
Act as an econometrics and Python tutor. Check whether my WAGE1 data loaded correctly (expected 526 observations and 24 variables). Check the column names, female and married coding, missing values, marrstat classification, and whether group counts sum to 526. Point out errors and explain fixes. Do not invent results.

Code and output:
[PASTE CODE AND OUTPUT]

## 4 - Review the regression
Act as an econometrics professor. Check that my model is exactly: lwage ~ sfemale + mfemale + mmale + educ + exper + tenure. Confirm that single males are the omitted reference group and that I have avoided the dummy-variable trap. Explain the meaning of mmale. Do not add predictors to the required main model.

My code:
[PASTE CODE]

## 5 - Interpret actual regression output
Act as an econometrics professor. Interpret my actual OLS output. Focus on the mmale coefficient, standard error, t-statistic, p-value, confidence interval, and exact percentage difference using 100*(exp(coefficient)-1). Explain whether the results support a positive marriage premium for men. Use only the numbers I provide; do not invent results or claim causation.

Regression output:
[PASTE OUTPUT]

## 6 - Review the final report
Act as my university econometrics lecturer. Review my WAGE1 report. Check the research question, variable definitions, marrstat coding, scatter plot, regression formula, omitted group, mmale interpretation, statistical significance, percentage calculation, screenshots, limitations, and conclusion. Identify missing or incorrect items. Do not invent findings.

My report:
[UPLOAD OR PASTE REPORT]
