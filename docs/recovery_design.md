\# CloudSentinel — Recovery Design



\## 1. Objective



The recovery subsystem evaluates infrastructure incidents and generates safe, explainable recovery recommendations.



Its primary objective is to assist cloud operators in selecting appropriate recovery actions without automatically modifying AWS infrastructure.



\## 2. Recovery Workflow



```text

Incident Received

&#x20;      |

&#x20;      v

Incident Analysis

&#x20;      |

&#x20;      v

Root Cause Identification

&#x20;      |

&#x20;      v

Dependency Evaluation

&#x20;      |

&#x20;      v

Risk Assessment

&#x20;      |

&#x20;      v

Recovery Recommendation

&#x20;      |

&#x20;      v

Approval Evaluation

&#x20;      |

&#x20;      v

Human Review

```



\## 3. Recovery Recommendation Categories



\### Read-Only Actions



These actions are intended for investigation and diagnosis.



Examples:

\- Inspect instance health.

\- Review resource configuration.

\- Examine monitoring information.

\- Investigate service dependencies.



Read-only recommendations do not authorize infrastructure modifications.



\### Remediation Actions



These recommendations describe possible corrective actions.



Examples:

\- Restart an unhealthy service.

\- Review and restore an incorrect configuration.

\- Investigate a resource availability problem.



These are recommendations only. CloudSentinel does not execute them automatically.



\## 4. Approval Lifecycle



Remediation recommendations requiring approval follow this lifecycle:



1\. Generate an approval request.

2\. Assign a unique approval identifier.

3\. Associate the request with its incident.

4\. Set the initial status to `PENDING`.

5\. Require an authorized human decision.

6\. Validate the decision.

7\. Record the approval result.



Possible decision outcomes:



| Decision | Status |

|---|---|

| Awaiting decision | PENDING |

| Human accepts recommendation | APPROVED |

| Human declines recommendation | REJECTED |

| Approval not applicable | NOT\_REQUIRED |



\## 5. Safety Controls



The following safety controls are enforced:



\- Remediation recommendations require approval.

\- Approval decisions must be valid.

\- An approval request must have an associated incident.

\- Approval execution flags remain disabled.

\- Recording an approval does not invoke AWS remediation.

\- No automatic EC2 restart, termination, or configuration modification occurs.



Even an `APPROVED` decision does not enable automated execution.



\## 6. Failure Scenarios



| Scenario | Expected handling |

|---|---|

| Unsupported incident type | Report analysis unavailable |

| Invalid recommendation | Reject invalid approval request |

| Missing approval identifier | Reject invalid record |

| Missing incident identifier | Reject invalid record |

| Execution enabled unexpectedly | Reject unsafe approval record |

| AWS persistence failure | Log and report processing failure |



\## 7. Human-in-the-Loop Design



CloudSentinel separates three responsibilities:



1\. Analysis — understand the incident.

2\. Recommendation — propose a recovery action.

3\. Authorization — allow a human to review and decide.



This separation reduces accidental changes and provides a foundation for auditable cloud operations.



\## 8. Future Enhancements



\- Authenticated approval interface.

\- Approval expiration and escalation.

\- Immutable audit history.

\- Role-based approval permissions.

\- Recovery simulation before execution.

\- Manual operator execution integration.

\- Approval metrics and reporting.



\## 9. Current Implementation Boundary



The current implementation supports recommendation generation, approval request creation, approval decision validation, and safe persistence.



It does not provide a production-ready approval portal or automated remediation execution.



