\# CloudSentinel — System Architecture



\## 1. Overview



CloudSentinel is an event-driven AWS cloud incident detection and safe recovery recommendation platform.



It receives infrastructure incident events, processes them asynchronously, evaluates incident characteristics, identifies potential root causes, and generates recovery recommendations.



The architecture separates incident ingestion, analysis, persistence, notification, and human approval.



\## 2. Architecture Components



\### Amazon API Gateway

Provides HTTP endpoints for:

\- Health checks.

\- Incident submission.

\- Incident retrieval.



\### Amazon EventBridge

Provides an event-driven integration point for infrastructure incident events.



\### Amazon SQS

Acts as the messaging layer between incident ingestion and processing.



Benefits:

\- Decoupled processing.

\- Improved reliability.

\- Asynchronous execution.

\- Reduced direct dependency between event producers and processors.



\### AWS Lambda

Runs the incident processing application.



Responsibilities:

\- Validate incoming events.

\- Process queued incidents.

\- Invoke the analysis workflow.

\- Persist incident records.

\- Store evidence.

\- Publish notifications.



\### Incident Analysis Engine

Evaluates incident information and determines relevant incident characteristics.



\### Dependency Engine

Evaluates relationships between infrastructure components to support incident analysis.



\### Root Cause Engine

Identifies potential causes using incident information and dependency context.



\### Risk Engine

Evaluates incident risk and supports recovery recommendation decisions.



\### Recovery Engine

Generates recovery recommendations based on incident analysis.



\### Approval Engine

Creates approval requests for remediation recommendations and records approval decisions.



Approval does not enable automated AWS remediation.



\## 3. Data Storage



\### Amazon DynamoDB



Stores structured incident and approval information.



Planned tables:

\- Incidents

\- Approvals

\- Approval Audit



\### Amazon S3



Stores incident evidence and related supporting objects.



\### Amazon SNS



Publishes incident notifications to configured subscribers.



\## 4. Incident Processing Flow



1\. An incident arrives through API Gateway or EventBridge.

2\. The ingestion handler validates the incident.

3\. The incident is submitted to Amazon SQS.

4\. Lambda processes the queued message.

5\. The analysis workflow evaluates the incident.

6\. Root cause and dependency analysis provide supporting context.

7\. The risk engine evaluates incident risk.

8\. The recovery engine generates recommendations.

9\. The approval engine creates approval requests where required.

10\. Incident and approval information is persisted.

11\. Evidence is stored in S3.

12\. Notifications are published through SNS.



\## 5. Safety Architecture



CloudSentinel follows a human-controlled recovery model.



\- Read-only recommendations do not require remediation approval.

\- Remediation recommendations requiring approval remain pending.

\- Approval decisions are recorded separately.

\- `execution\_allowed` remains false.

\- No automated remediation action is executed.



This design reduces the risk of unintended infrastructure changes.



\## 6. Infrastructure as Code



Terraform configuration is organized into reusable modules for AWS infrastructure.



The infrastructure includes API Gateway, Lambda, IAM, DynamoDB, S3, SNS, SQS, and EventBridge components.



Infrastructure changes must be reviewed through Terraform plans before deployment.



\## 7. Reliability Considerations



\- Queue-based processing separates ingestion from execution.

\- Lambda supports event-driven processing.

\- DynamoDB provides structured incident persistence.

\- S3 provides evidence storage.

\- SNS supports notification delivery.

\- Modular Python engines support independent testing.



\## 8. Architecture Limitations



The current design is a portfolio project and should not be considered production-ready without additional controls.



Further production work would include:

\- Authentication and authorization for API endpoints.

\- Idempotent message processing.

\- Dead-letter queue monitoring and recovery procedures.

\- Encryption and retention policy validation.

\- CloudWatch dashboards and alarms.

\- Load and failure testing.

\- Operational monitoring and alerting.



