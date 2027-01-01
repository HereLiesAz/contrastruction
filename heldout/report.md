# Free-teacher run: 39 accepted of 45 decided (87%)

teacher: {"backend": "openai", "model": "teacher", "fewshot": 2, "temperature": "0.3", "prompt_version": "p5"}  prompt_version: p5  seconds per target: 73.8

Accepted means the step validators, the exact-quote check, the wording guard and the copy check passed. It says nothing about whether the reading is fair. Read the human sample first.

~~~
accept rate by kind
argument                       0/1    0%
blog_claim                     2/2    100%
corporate_text                 1/1    100%
forum_claim                   13/13   100%
pd_paragraph                  12/12   100%
rule                           8/12   67%
slogan                         3/4    75%

by source pool
Cornell LII                    8/12   67%
Hacker News                   13/13   100%
Project Gutenberg             10/10   100%
Wikipedia                      4/5    80%
Wikisource                     2/3    67%
blog pages                     2/2    100%

by topic
(none)                        39/45   87%
~~~

~~~
rejections by failure code
FAIL_DIFFERANCE             4
FAIL_HIERARCHY              1
FAIL_NO_BINARY              1

first-try validity by step (calls that passed without a retry)
read                        45/45  100%
distinction                 37/46  80%
hierarchy                   42/44  96%
differance                  37/43  86%
second                      35/39  90%
residue                     39/39  100%
~~~

labels: {'STATED': 27, 'INFERRED': 12}  undermines: {'hierarchy': 38, 'reading': 1}  flags for the human sample: {'betrayal_is_evidence': 18, 'short_betrayal': 1, 'long_betrayal': 11}

balance warnings (accepted rows only):

~~~
undermines 'hierarchy' is 38/39 = 97%, outside 30%-70%
undermines 'reading' is 1/39 = 3%, outside 30%-70%
~~~
