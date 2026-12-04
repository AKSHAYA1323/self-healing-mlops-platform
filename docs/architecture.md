# Architecture Overview – Self-Healing MLOps Platform

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        JENKINS CI/CD PIPELINE                       │
│  Checkout → Test → Build Image → Terraform Apply → Ansible Deploy  │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ triggers
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│                       UBUNTU / WSL2 HOST                             │
│                                                                      │
│  ┌──────────────┐     ┌────────────────────────────────────────┐    │
│  │   Terraform   │────▶│  Docker Container: deepvision-mlops    │    │
│  │  (Provision)  │     │                                        │    │
│  └──────────────┘     │   FastAPI  (port 8000)                 │    │
│                        │   ├── GET  /health                     │    │
│  ┌──────────────┐     │   ├── POST /predict/{model}            │    │
│  │   Ansible     │────▶│   └── GET  /models                    │    │
│  │  (Deploy /    │     │                                        │    │
│  │   Recover)    │     │   ModelManager                         │    │
│  └──────────────┘     │   ├── SimpleCNN                        │    │
│        ▲               │   ├── CSRNet                           │    │
│        │               │   ├── MobileNetCSRNet                  │    │
│        │               │   └── RandomForest                     │    │
│        │               └────────────────────────────────────────┘    │
│        │                           ▲                                 │
│        │                           │ monitors /health                │
│  ┌─────┴──────────────────────────┐│                                 │
│  │        NAGIOS CORE             ││                                 │
│  │                                ││                                 │
│  │  check_mlops_health ───────────┘│                                 │
│  │  check_mlops_port               │                                 │
│  │                                  │                                 │
│  │  Event Handler (HARD CRITICAL): │                                 │
│  │  └── self_heal_handler.sh       │                                 │
│  │       ├── Cooldown lockfile     │                                 │
│  │       ├── Max 3 retries         │                                 │
│  │       └── Calls recover.yml ────┘                                 │
│  └──────────────────────────────────┘                                │
└──────────────────────────────────────────────────────────────────────┘
```

## Self-Healing Loop

1. **Nagios** polls `GET /health` every 60 seconds
2. If 3 consecutive checks fail → state transitions to **HARD CRITICAL**
3. Nagios fires `self_heal_handler.sh` event handler
4. The handler checks cooldown (60s) and retry count (max 3)
5. If allowed, it runs `ansible-playbook recover.yml`
6. Ansible stops the failed container, redeploys it, and verifies `/health`
7. On success → counter resets.  On failure after 3 retries → alert for manual intervention

## Technology Relationships

| Layer | Tool | Role |
|-------|------|------|
| Application | FastAPI + PyTorch | ML inference API |
| Containerization | Docker | Reproducible packaging |
| Infrastructure | Terraform (Docker provider) | Declarative provisioning |
| Configuration | Ansible | Deployment & recovery automation |
| Monitoring | Nagios Core | Health checking & event triggers |
| CI/CD | Jenkins | Automated build–test–deploy pipeline |

