# 🧭 P8: The coordinator's work

Measured from the transcripts by `python3 .claude/scripts/reports/progress.py coordinator --phase P8 --write` (TKT-10, TKT-30): the main session and the agents it started outside the ticket workflows (the Agent tool), by the branch they worked on. `efficiency.py collect` reads it; never edit it by hand.

<!-- coordinator -->
| Measure | Value |
| --- | --- |
| 🕒 From | 2026-12-17 20:23:47 |
| 🕒 To | 2026-12-23 16:44:25 |
| 💬 Main sessions | 2 |
| 🤖 Helper agents (outside the workflows) | 73 |
| ⏱️ Active time (rows at most 5 minutes apart) | 104h03m36s |
| 🪙 Tokens (input, output, cache write, cache read) | 2175.62M |

| Work | Active time | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- |
| 🧰 Harness and fix branches (feature/harness-*, bugfix/*, hotfix/*) | 1h12m48s | 0k | 192k | 771k | 29.02M | 29.99M |
| 🎫 Tickets' branch (feature/tickets) | 88h39m08s | 19k | 20.84M | 64.55M | 1800.96M | 1886.36M |
| ⚪ Other branches (develop, specifications, none) | 14h11m40s | 2k | 2.97M | 9.60M | 246.70M | 259.27M |

| Branch | Kind | Active time | Tokens |
| --- | --- | --- | --- |
| `feature/tickets` | tickets | 88h39m08s | 1886.36M |
| `feature/harness-changed-task-reruns` | harness | 37m13s | 12.98M |
| `worktree-wf_eae742e8-9b3-20` | other | 20m25s | 9.57M |
| `feature/harness-pytest-failure-file` | harness | 21m58s | 9.38M |
| `feature/engine-mypy-truthy` | other | 18m21s | 9.04M |
| `worktree-wf_eae742e8-9b3-8` | other | 19m45s | 7.71M |
| `worktree-wf_4f2e88ce-f8e-51` | other | 11m56s | 7.12M |
| `worktree-wf_267b2aa7-c96-7` | other | 17m35s | 5.66M |
| `worktree-wf_2fd6fdf8-ccb-36` | other | 28m49s | 5.27M |
| `worktree-wf_c5351a8d-d17-24` | other | 20m04s | 4.84M |
| `worktree-wf_f40b2330-0c4-30` | other | 16m51s | 4.68M |
| `feature/harness-start-stale-base` | harness | 8m42s | 4.64M |
| `worktree-wf_a19ed47f-d8f-28` | other | 8m36s | 4.50M |
| `worktree-wf_fd6ab242-2b6-17` | other | 7m25s | 4.10M |
| `worktree-wf_4f2e88ce-f8e-29` | other | 5m26s | 3.77M |
| `worktree-wf_eae742e8-9b3-18` | other | 8m02s | 3.57M |
| `worktree-wf_23da9e27-0fd-15` | other | 5m26s | 3.46M |
| `worktree-wf_eae742e8-9b3-16` | other | 4m43s | 3.25M |
| `worktree-wf_eca7a2d9-dc2-5` | other | 3m51s | 3.23M |
| `feature/harness-stopped-run-slots` | harness | 4m53s | 2.98M |
| `worktree-wf_dfbc4047-dd7-15` | other | 8m36s | 2.88M |
| `worktree-wf_db1f82d6-9a6-24` | other | 6m35s | 2.80M |
| `worktree-wf_cf232bb3-965-5` | other | 7m17s | 2.79M |
| `worktree-wf_2b625c5b-0f0-13` | other | 9m14s | 2.75M |
| `worktree-wf_b8b56b23-e9d-23` | other | 7m57s | 2.67M |
| `worktree-wf_f40b2330-0c4-45` | other | 6m27s | 2.67M |
| `worktree-wf_7ead0049-c5d-12` | other | 18m00s | 2.66M |
| `worktree-wf_cf232bb3-965-33` | other | 6m06s | 2.60M |
| `worktree-wf_2fd6fdf8-ccb-31` | other | 8m07s | 2.49M |
| `worktree-wf_31080338-b36-10` | other | 5m32s | 2.48M |
| `worktree-wf_ddadea4e-bcc-24` | other | 25m26s | 2.44M |
| `worktree-wf_bb614ac9-8b9-37` | other | 2m43s | 2.43M |
| `worktree-wf_afa79cc1-a90-43` | other | 1m29s | 2.40M |
| `worktree-wf_5625a377-b36-8` | other | 5m01s | 2.36M |
| `worktree-wf_0b91b550-753-20` | other | 10m42s | 2.29M |
| `worktree-wf_d8cce161-092-32` | other | 13m07s | 2.27M |
| `worktree-wf_47b9750e-dc1-8` | other | 11m56s | 2.27M |
| `worktree-wf_e7c61c85-c18-49` | other | 4m23s | 2.24M |
| `worktree-wf_0b91b550-753-8` | other | 5m07s | 2.23M |
| `worktree-wf_db1f82d6-9a6-35` | other | 3m36s | 2.20M |
| `worktree-wf_9ecf0b2a-c29-20` | other | 1m15s | 2.20M |
| `worktree-wf_d2df3b13-f42-9` | other | 11m23s | 2.20M |
| `worktree-agent-ade542637947cd347` | other | 3m09s | 2.17M |
| `worktree-wf_2fd6fdf8-ccb-18` | other | 7m36s | 2.14M |
| `worktree-wf_ddadea4e-bcc-15` | other | 6m28s | 2.13M |
| `worktree-wf_db1f82d6-9a6-6` | other | 6m37s | 2.13M |
| `worktree-wf_85386efc-d6c-40` | other | 3m59s | 2.10M |
| `worktree-wf_85386efc-d6c-12` | other | 2m23s | 1.95M |
| `worktree-wf_eae742e8-9b3-13` | other | 8m21s | 1.93M |
| `worktree-wf_807eb266-bb6-23` | other | 4m34s | 1.90M |
| `worktree-wf_d8f76328-1d4-9` | other | 3m27s | 1.87M |
| `worktree-wf_db1f82d6-9a6-38` | other | 4m48s | 1.86M |
| `worktree-wf_4f2e88ce-f8e-21` | other | 0m52s | 1.81M |
| `worktree-wf_bced469c-59f-24` | other | 6m27s | 1.81M |
| `worktree-wf_f5327dd2-ccb-9` | other | 1m24s | 1.77M |
| `worktree-wf_d560b57a-1fb-18` | other | 6m13s | 1.77M |
| `worktree-wf_bae58797-89e-6` | other | 6m32s | 1.74M |
| `worktree-wf_e8c79f95-68d-5` | other | 11m06s | 1.68M |
| `worktree-wf_4f2e88ce-f8e-45` | other | 7m13s | 1.66M |
| `worktree-wf_807eb266-bb6-18` | other | 10m50s | 1.66M |
| `worktree-wf_0ddfb0a5-3b3-42` | other | 24m05s | 1.66M |
| `worktree-wf_f40b2330-0c4-42` | other | 9m06s | 1.64M |
| `worktree-wf_d4ab65b0-8f6-40` | other | 2m00s | 1.63M |
| `worktree-wf_bae58797-89e-17` | other | 3m08s | 1.58M |
| `worktree-wf_88f1b183-b1d-26` | other | 9m57s | 1.56M |
| `worktree-wf_bb614ac9-8b9-42` | other | 17m17s | 1.56M |
| `worktree-wf_b7fe2faa-c7d-21` | other | 1m41s | 1.56M |
| `worktree-wf_deb2a10a-ad6-8` | other | 5m02s | 1.55M |
| `worktree-wf_f85a8032-aeb-14` | other | 0m48s | 1.55M |
| `worktree-wf_db7de7e6-d5e-18` | other | 2m19s | 1.55M |
| `worktree-wf_d4ab65b0-8f6-10` | other | 2m37s | 1.53M |
| `worktree-wf_a826b617-ec0-30` | other | 0m30s | 1.51M |
| `worktree-wf_db1f82d6-9a6-18` | other | 3m22s | 1.48M |
| `worktree-wf_2b625c5b-0f0-26` | other | 1m56s | 1.44M |
| `worktree-wf_dee6439b-f73-16` | other | 5m19s | 1.42M |
| `worktree-wf_e7c61c85-c18-54` | other | 3m11s | 1.38M |
| `worktree-wf_dee6439b-f73-31` | other | 3m55s | 1.37M |
| `worktree-wf_dee6439b-f73-13` | other | 6m58s | 1.36M |
| `worktree-wf_a826b617-ec0-8` | other | 3m33s | 1.36M |
| `worktree-wf_afa79cc1-a90-22` | other | 8m58s | 1.35M |
| `worktree-wf_e0ba09cc-696-26` | other | 2m39s | 1.34M |
| `worktree-wf_39032f68-03e-14` | other | 6m38s | 1.32M |
| `worktree-wf_e0ba09cc-696-14` | other | 2m49s | 1.32M |
| `worktree-wf_fe11be5d-989-18` | other | 3m43s | 1.29M |
| `worktree-wf_3e1bd0ac-d58-17` | other | 16m32s | 1.29M |
| `worktree-wf_a19ed47f-d8f-25` | other | 4m34s | 1.28M |
| `worktree-wf_fd6ab242-2b6-24` | other | 0m36s | 1.25M |
| `worktree-wf_b7fe2faa-c7d-22` | other | 2m34s | 1.25M |
| `worktree-wf_a546de89-872-21` | other | 6m01s | 1.23M |
| `worktree-wf_4f2e88ce-f8e-43` | other | 5m01s | 1.19M |
| `worktree-wf_a55f581e-83b-12` | other | 2m07s | 1.13M |
| `worktree-wf_c8f4e2dc-978-9` | other | 4m50s | 1.13M |
| `worktree-wf_f40b2330-0c4-10` | other | 1m52s | 1.09M |
| `worktree-wf_ad4f953d-002-11` | other | 2m58s | 1.07M |
| `worktree-wf_e787d558-599-14` | other | 0m26s | 1.06M |
| `worktree-wf_3e1bd0ac-d58-26` | other | 2m31s | 1.05M |
| `worktree-wf_93db31e9-776-20` | other | 4m28s | 1.04M |
| `worktree-wf_fe3fac42-d37-11` | other | 4m11s | 1.02M |
| `worktree-wf_d8f76328-1d4-14` | other | 5m41s | 1.01M |
| `worktree-wf_26ba4124-10e-16` | other | 2m39s | 1.00M |
| `worktree-wf_0b91b550-753-26` | other | 2m11s | 993k |
| `worktree-wf_d8f76328-1d4-44` | other | 6m50s | 987k |
| `worktree-wf_7618c692-a99-22` | other | 3m18s | 930k |
| `worktree-wf_d2df3b13-f42-16` | other | 5m41s | 891k |
| `worktree-wf_eca7a2d9-dc2-22` | other | 4m05s | 882k |
| `worktree-wf_85386efc-d6c-8` | other | 2m11s | 880k |
| `worktree-wf_d4ab65b0-8f6-36` | other | 1m58s | 842k |
| `worktree-wf_bb614ac9-8b9-9` | other | 2m38s | 838k |
| `worktree-wf_0d013275-a76-6` | other | 1m01s | 829k |
| `worktree-wf_7ead0049-c5d-27` | other | 3m08s | 826k |
| `worktree-wf_f01015ac-55a-21` | other | 5m09s | 818k |
| `worktree-wf_18160ef9-7ff-21` | other | 2m10s | 784k |
| `worktree-wf_a18a52db-1ab-9` | other | 4m47s | 751k |
| `worktree-wf_2fd6fdf8-ccb-24` | other | 10m58s | 743k |
| `worktree-wf_dfbc4047-dd7-21` | other | 3m49s | 730k |
| `worktree-wf_f85a8032-aeb-21` | other | 1m39s | 727k |
| `worktree-wf_23d2856f-7e4-14` | other | 2m23s | 723k |
| `worktree-wf_bfc728e3-015-17` | other | 0m06s | 723k |
| `worktree-wf_23da9e27-0fd-25` | other | 1m10s | 717k |
| `worktree-wf_e733d258-b84-19` | other | 0m38s | 691k |
| `worktree-wf_2b625c5b-0f0-34` | other | 4m49s | 668k |
| `worktree-wf_0b566fbb-64c-27` | other | 3m25s | 639k |
| `worktree-wf_6f28c186-a6d-19` | other | 2m53s | 639k |
| `worktree-wf_bb614ac9-8b9-23` | other | 4m42s | 609k |
| `worktree-wf_314e676a-609-19` | other | 2m19s | 603k |
| `worktree-wf_d4ab65b0-8f6-21` | other | 1m52s | 591k |
| `worktree-wf_a19ed47f-d8f-15` | other | 2m59s | 586k |
| `worktree-wf_b8b56b23-e9d-11` | other | 0m28s | 569k |
| `worktree-wf_db1f82d6-9a6-11` | other | 5m12s | 560k |
| `worktree-wf_ddadea4e-bcc-20` | other | 1m46s | 544k |
| `worktree-wf_cf232bb3-965-32` | other | 0m14s | 512k |
| `worktree-wf_0bad5559-3e3-14` | other | 1m22s | 500k |
| `worktree-wf_d560b57a-1fb-5` | other | 0m21s | 496k |
| `worktree-wf_0c1fa2bd-aea-7` | other | 4m30s | 492k |
| `worktree-wf_8168e4ed-c26-19` | other | 2m27s | 491k |
| `worktree-wf_d560b57a-1fb-9` | other | 0m31s | 486k |
| `worktree-wf_26ba4124-10e-31` | other | 1m37s | 484k |
| `worktree-wf_e733d258-b84-48` | other | 1m56s | 483k |
| `worktree-wf_d8f76328-1d4-31` | other | 0m49s | 482k |
| `worktree-wf_0b566fbb-64c-16` | other | 2m16s | 472k |
| `worktree-wf_47b9750e-dc1-14` | other | 1m50s | 450k |
| `worktree-wf_db7de7e6-d5e-15` | other | 2m20s | 450k |
| `worktree-wf_85386efc-d6c-35` | other | 1m36s | 418k |
| `worktree-wf_3e1bd0ac-d58-24` | other | 4m25s | 382k |
| `worktree-wf_eca7a2d9-dc2-17` | other | 2m23s | 382k |
| `worktree-wf_eca7a2d9-dc2-25` | other | 1m23s | 369k |
| `worktree-wf_6f28c186-a6d-29` | other | 2m08s | 365k |
| `worktree-wf_f40b2330-0c4-11` | other | 0m08s | 355k |
| `worktree-wf_39032f68-03e-11` | other | 1m20s | 350k |
| `worktree-wf_a18a52db-1ab-8` | other | 0m05s | 345k |
| `worktree-wf_eca7a2d9-dc2-27` | other | 5m43s | 341k |
| `worktree-wf_227f4403-913-7` | other | 0m26s | 339k |
| `worktree-wf_7618c692-a99-8` | other | 0m04s | 329k |
| `worktree-wf_a546de89-872-28` | other | 7m33s | 323k |
| `worktree-wf_4aef3b8e-b11-20` | other | 2m07s | 308k |
| `worktree-wf_db1f82d6-9a6-9` | other | 0m09s | 300k |
| `worktree-wf_4aef3b8e-b11-21` | other | 2m07s | 300k |
| `worktree-wf_f01015ac-55a-5` | other | 0m07s | 299k |
| `worktree-wf_c6123ad5-3e1-11` | other | 2m50s | 298k |
| `worktree-wf_85386efc-d6c-29` | other | 1m31s | 289k |
| `worktree-wf_e0ba09cc-696-43` | other | 2m30s | 283k |
| `worktree-wf_c5351a8d-d17-11` | other | 1m49s | 244k |
| `worktree-wf_eca7a2d9-dc2-32` | other | 1m04s | 230k |
| `worktree-wf_db1f82d6-9a6-19` | other | 0m16s | 229k |
| `worktree-wf_d8f76328-1d4-22` | other | 0m14s | 228k |
| `worktree-wf_4e56c039-668-21` | other | 1m19s | 220k |
| `worktree-wf_4aef3b8e-b11-53` | other | 2m26s | 218k |
| `worktree-wf_0d013275-a76-10` | other | 0m20s | 210k |
| `worktree-wf_4babbc71-1c9-15` | other | 2m09s | 207k |
| `worktree-wf_bced469c-59f-37` | other | 0m08s | 202k |
| `worktree-wf_88f1b183-b1d-47` | other | 0m20s | 186k |
| `worktree-wf_c6123ad5-3e1-7` | other | 0m26s | 180k |
| `worktree-wf_bae58797-89e-39` | other | 0m01s | 177k |
| `worktree-wf_a18a52db-1ab-7` | other | 0m03s | 171k |
| `worktree-wf_26ba4124-10e-28` | other | 2m34s | 171k |
| `worktree-wf_23da9e27-0fd-20` | other | 2m23s | 150k |
| `worktree-wf_a1be208b-998-5` | other | 0m03s | 150k |
| `worktree-wf_88f1b183-b1d-13` | other | 0m01s | 0k |
| `worktree-wf_23da9e27-0fd-30` | other | 0m22s | 0k |
| `worktree-wf_0ddfb0a5-3b3-16` | other | 0m00s | 0k |
| `worktree-wf_eae742e8-9b3-11` | other | 0m02s | 0k |
| `worktree-wf_bae58797-89e-27` | other | 0m03s | 0k |
| `worktree-wf_bae58797-89e-41` | other | 0m38s | 0k |
| `worktree-wf_a1be208b-998-7` | other | 0m28s | 0k |
| `worktree-wf_3e1bd0ac-d58-10` | other | 0m07s | 0k |
<!-- /coordinator -->
