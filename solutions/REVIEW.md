# Local review packet

Python with Codex assistance throughout. Only Dapr OSS evidence is included. Each section corresponds to one submission. Attach the PNG files directly and include the output shown below.

## [challenge-01](challenge-01) · [Official brief](https://github.com/diagrid-labs/advent-of-workflow/issues/8)

The extracted catalogue order feeds the score lookup, then gift assignment.

[run · pole01-1144da3ab](challenge-01/run.json) · [Event History](challenge-01/run.png)

```json
{
  "child": "Ada",
  "letterId": "L-0042",
  "wishes": [
    "BIK",
    "CHM",
    "PUP"
  ],
  "niceScore": 92,
  "giftCode": "GIFT-BIK-0042"
}
```


## [challenge-02](challenge-02) · [Official brief](https://github.com/diagrid-labs/advent-of-workflow/issues/9)

All six activities are scheduled before the join. Only good toys contribute weight.

[run · pole02-92238b1ec](challenge-02/run.json) · [Event History](challenge-02/run.png)

```json
{
  "crateId": "CR-7",
  "count": 6,
  "built": 5,
  "defective": [
    "YOYO"
  ],
  "totalWeightGrams": 5000
}
```


## [challenge-03](challenge-03) · [Official brief](https://github.com/diagrid-labs/advent-of-workflow/issues/10)

Run A uses the operator event. Run B waits for the durable ten-second timeout.

[operator · pole03-a6180d407](challenge-03/operator.json) · [Event History](challenge-03/operator.png)

```json
{
  "score": 50,
  "band": "grey",
  "verdict": "naughty",
  "decidedBy": "operator",
  "giftBudget": 0
}
```

[timeout · pole03-984cc403c](challenge-03/timeout.json) · [Event History](challenge-03/timeout.png)

```json
{
  "score": 50,
  "band": "grey",
  "verdict": "nice",
  "decidedBy": "timeout",
  "giftBudget": 100
}
```


## [challenge-04](challenge-04) · [Official brief](https://github.com/diagrid-labs/advent-of-workflow/issues/11)

Each generation reads one row. The final screenshot shows the short fresh history.

[run · pole04-090901f4a](challenge-04/run.json) · [Event History](challenge-04/run.png)

```json
{
  "cyclesRun": 4,
  "alerts": [
    {
      "cycle": 2,
      "metric": "heartRate",
      "value": 91
    },
    {
      "cycle": 3,
      "metric": "harnessTension",
      "value": 455
    }
  ],
  "alertCount": 2,
  "status": "flight-ready"
}
```


## [challenge-05](challenge-05) · [Official brief](https://github.com/diagrid-labs/advent-of-workflow/issues/12)

The parent combines three district children in input order.

[run · pole05-07ee7df93](challenge-05/run.json) · [Event History](challenge-05/run.png)

```json
{
  "planId": "PLAN-24",
  "districts": [
    {
      "district": "north-ridge",
      "households": 120,
      "sleighLoads": 3,
      "manifestId": "MAN-north-ridge"
    },
    {
      "district": "glacier-bay",
      "households": 75,
      "sleighLoads": 2,
      "manifestId": "MAN-glacier-bay"
    },
    {
      "district": "aurora-flats",
      "households": 210,
      "sleighLoads": 5,
      "manifestId": "MAN-aurora-flats"
    }
  ],
  "totalHouseholds": 405,
  "totalSleighLoads": 10
}
```


## [challenge-06](challenge-06) · [Official brief](https://github.com/diagrid-labs/advent-of-workflow/issues/13)

Retry counters use SQLite through the Dapr state API. SupplierClosed is a dedicated exception and the order has no retry policy.

[run · pole06-71401f14a](challenge-06/run.json) · [Event History](challenge-06/run.png)

```json
{
  "tubes": [
    {
      "tubeId": "T1",
      "attempts": 3
    },
    {
      "tubeId": "T2",
      "attempts": 1
    },
    {
      "tubeId": "T3",
      "attempts": 2
    },
    {
      "tubeId": "T4",
      "attempts": 1
    },
    {
      "tubeId": "T5",
      "attempts": 3
    },
    {
      "tubeId": "T6",
      "attempts": 1
    }
  ],
  "worn": [
    "T1",
    "T3",
    "T5"
  ],
  "wornCount": 3,
  "totalAttempts": 11,
  "replacement": {
    "status": "failed",
    "reason": "supplier closed"
  }
}
```


## [challenge-07](challenge-07) · [Official brief](https://github.com/diagrid-labs/advent-of-workflow/issues/14)

Each successful reservation adds its release receipt to a stack. The exhausted pilot assignment triggers reverse-order releases.

[run · pole07-02d660dcd](challenge-07/run.json) · [Event History](challenge-07/run.png)

```json
{
  "status": "compensated",
  "failedStep": "assign_pilot",
  "completed": [
    "reserve_stock",
    "reserve_wrapping_line",
    "reserve_sleigh_bay"
  ],
  "compensations": [
    "release_sleigh_bay",
    "release_wrapping_line",
    "release_stock"
  ],
  "compensationsRun": 3
}
```


## [challenge-08](challenge-08) · [Official brief](https://github.com/diagrid-labs/advent-of-workflow/issues/15)

POST /start, GET status, POST pause, GET suspended, POST resume, GET until awaiting decision, POST go-no-go with go, GET completed and capture. POST rerun from event 7, GET completed and capture. POST purge on rerun then original. A separate launch exercised terminate, status and purge. See calls.jsonl.

[original · pole08-f8785e81c](challenge-08/original.json) · [Event History](challenge-08/original.png)

```json
{
  "stages": [
    {
      "stage": "fuel",
      "status": "complete"
    },
    {
      "stage": "align-gyros",
      "status": "complete"
    },
    {
      "stage": "warm-engines",
      "status": "complete"
    },
    {
      "stage": "ignite",
      "status": "complete"
    }
  ],
  "status": "launched",
  "stagesCompleted": 4
}
```

[rerun · pole08-b748cce47](challenge-08/rerun.json) · [Event History](challenge-08/rerun.png)

```json
{
  "stages": [
    {
      "stage": "fuel",
      "status": "complete"
    },
    {
      "stage": "align-gyros",
      "status": "complete"
    },
    {
      "stage": "warm-engines",
      "status": "complete"
    },
    {
      "stage": "ignite",
      "status": "complete"
    }
  ],
  "status": "launched",
  "stagesCompleted": 4
}
```


## [challenge-09](challenge-09) · [Official brief](https://github.com/diagrid-labs/advent-of-workflow/issues/16)

The v1 process exited with its instance waiting. The v2 process registered both versions, observed v1 running after restart and sent dispatch to both. See deployment.log. The in-flight instance was pole09-499ae2674. I sent dispatch at 2026-12-27T15:42:23.176396+00:00.

[v1 · pole09-499ae2674](challenge-09/v1.json) · [Event History](challenge-09/v1.png)

```json
{
  "version": "v1",
  "routes": [
    {
      "region": "north",
      "legs": 4
    },
    {
      "region": "east",
      "legs": 3
    }
  ],
  "totalLegs": 7
}
```

[v2 · pole09-6fd8a0561](challenge-09/v2.json) · [Event History](challenge-09/v2.png)

```json
{
  "version": "v2",
  "routes": [
    {
      "region": "north",
      "legs": 4
    },
    {
      "region": "east",
      "legs": 3
    }
  ],
  "totalLegs": 7,
  "airspace": "clear"
}
```


## [challenge-10](challenge-10) · [Official brief](https://github.com/diagrid-labs/advent-of-workflow/issues/17)

The sidecar loads config.yaml with a maximum of three assemble activities. Each crate owns its retry keys.

[run · pole10-6883a229f](challenge-10/run.json) · [Event History](challenge-10/run.png)

```json
{
  "crates": [
    {
      "crateId": "C1",
      "itemCount": 4,
      "weightGrams": 4050
    },
    {
      "crateId": "C2",
      "itemCount": 4,
      "weightGrams": 2350
    },
    {
      "crateId": "C3",
      "itemCount": 4,
      "weightGrams": 4200
    }
  ],
  "totalItems": 12,
  "totalWeightGrams": 10600
}
```


## [challenge-11](challenge-11) · [Official brief](https://github.com/diagrid-labs/advent-of-workflow/issues/18)

station scheduled paint and quality_check on southern-workshop. I sent shipment-confirmed before timeout using the SDK management client.

[Both apps running](challenge-11/apps.png)

[run · pole11-54ef181a2](challenge-11/run.json) · [Event History](challenge-11/run.png)

```json
{
  "shipmentId": "SH-21",
  "toys": [
    {
      "toy": "TRAIN",
      "colour": "red",
      "paintedBy": "southern-workshop",
      "attempts": 1
    },
    {
      "toy": "DOLL",
      "colour": "red",
      "paintedBy": "southern-workshop",
      "attempts": 1
    },
    {
      "toy": "KITE",
      "colour": "red",
      "paintedBy": "southern-workshop",
      "attempts": 2
    }
  ],
  "carrier": "polar-express",
  "paintAttempts": 4,
  "passed": true,
  "checkedBy": "southern-workshop"
}
```


## [challenge-12](challenge-12) · [Official brief](https://github.com/diagrid-labs/advent-of-workflow/issues/19)

The launch uses fan-out/fan-in, child workflows, task chaining, retries and an external event. station scheduled fuel_sleigh on hangar. SDK calls in order were start, status, pause, status, resume, status, raise go-no-go with go, status. See management.log.

[Both apps running](challenge-12/apps.png)

[run · pole12-8e5c4429e](challenge-12/run.json) · [Event History](challenge-12/run.png)

```json
{
  "launchId": "XMAS-EVE-26",
  "districts": [
    {
      "district": "north-ridge",
      "households": 120,
      "sleighLoads": 3,
      "manifestId": "MAN-north-ridge"
    },
    {
      "district": "glacier-bay",
      "households": 75,
      "sleighLoads": 2,
      "manifestId": "MAN-glacier-bay"
    },
    {
      "district": "aurora-flats",
      "households": 210,
      "sleighLoads": 5,
      "manifestId": "MAN-aurora-flats"
    }
  ],
  "totalSleighLoads": 10,
  "status": "launched",
  "fuelKg": 900,
  "fueledBy": "hangar"
}
```
