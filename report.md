# Free-teacher run: 589 accepted of 700 decided (84%)

teacher: {"backend": "openai", "model": "teacher", "fewshot": 2, "temperature": "0.3", "prompt_version": "p5"}  prompt_version: p5  seconds per target: 89.6

Accepted means the step validators, the exact-quote check, the wording guard and the copy check passed. It says nothing about whether the reading is fair. Read the human sample first.

~~~
accept rate by kind
forum_claim                  327/400  82%
pd_paragraph                 262/300  87%

by source pool
Hacker News                  327/400  82%
Project Gutenberg            262/300  87%

by topic
character_morals              24/27   89%
government_power             107/126  85%
health_environment           100/121  83%
language_meaning             110/133  83%
money_markets                 86/98   88%
society_culture               73/87   84%
technology_media              45/51   88%
work                          44/57   77%
~~~

~~~
rejections by failure code
FAIL_DIFFERANCE             51
FAIL_HIERARCHY              5
FAIL_NO_BINARY              47
FAIL_READ                   1
FAIL_SECOND                 2
WORDING                     5

first-try validity by step (calls that passed without a retry)
read                        695/700  99%
distinction                 558/767  73%
hierarchy                   644/652  99%
differance                  556/647  86%
second                      415/596  70%
residue                     594/594  100%
~~~

labels: {'STATED': 433, 'INFERRED': 156}  undermines: {'hierarchy': 556, 'reading': 33}  flags for the human sample: {'betrayal_is_evidence': 187, 'short_betrayal': 3, 'long_betrayal': 5}

balance warnings (accepted rows only):

~~~
undermines 'hierarchy' is 556/589 = 94%, outside 30%-70%
undermines 'reading' is 33/589 = 6%, outside 30%-70%
label 'STATED' is 433/589 = 74%, outside 30%-70%
label 'INFERRED' is 156/589 = 26%, outside 30%-70%
kind 'forum_claim' is 327/589 = 56%, above the 40% cap
pool 'Hacker News' is 327/589 = 56%, above the 40% cap
author 'Bertrand Russell' is 33/589 = 6%, above the 5% cap
author 'Thomas Hobbes' is 32/589 = 5%, above the 5% cap
author 'Henry David Thoreau' is 31/589 = 5%, above the 5% cap
author 'T. R. Malthus' is 31/589 = 5%, above the 5% cap
author 'Thorstein Veblen' is 31/589 = 5%, above the 5% cap
author 'Adam Smith' is 30/589 = 5%, above the 5% cap
~~~
