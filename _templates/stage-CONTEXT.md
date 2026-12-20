# {NN}_{stage-name} - {the job in five words}

One job: {the single thing this stage does}.

## Inputs
- Working (this run): `../{prev-stage-folder}/output/{file}`
- Reference (every run): `../_shared/rules.md`
- Reference (every run): `../characters/{name}/rules.md`

Do NOT load: {anything an eager agent would wrongly pull in}.

## Process
1. If an input is missing or empty, stop and say which.
2. {Transform, following the reference constraints.}
3. {Hard limits worth restating.}

## Outputs
- `{artifact}` -> `output/`

## Check
{Who or what checks, as one concrete act. A check that isn't a person writes `output/check.md`, first line `pass` or `fail: <why>`.}
