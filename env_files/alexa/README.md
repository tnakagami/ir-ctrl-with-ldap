## Define Environment Variables for Alexa

Create `./env_files/alexa/.env` and define the variables listed in the table below. This file is shared across the `django` containers.

| Name | Detail | Example |
| :--- | :--- | :--- |
| `ALEXA_IRC_SKILL_ID` | Alexa Developer Console skill ID used to verify that incoming requests originate from the authorized infrared controller custom skill. | `amzn1.ask.skill.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx` |
| `ALEXA_VERIFY_SIGNATURE` | Boolean flag enabling Alexa request signature (`Signature` / `SignatureCertChainUrl`) verification; defaults to `true` and should remain enabled in production. | `true` |

* Please see [`env.sample`](./env.sample) for details.