\# CloudSentinel — AWS Cost Analysis



\## 1. Objective



This document identifies the AWS services used by CloudSentinel and explains the factors that influence their operating costs.



Actual charges depend on AWS region, usage, configuration, data transfer, and applicable free-tier or promotional credits.



\## 2. AWS Services and Cost Drivers



| AWS Service | Purpose | Main Cost Driver |

|---|---|---|

| AWS Lambda | Incident processing | Requests and execution duration |

| API Gateway | Incident API | API requests and data transfer |

| EventBridge | Event ingestion | Events processed |

| Amazon SQS | Incident queue | Requests and payload operations |

| DynamoDB | Incident and approval storage | Read/write capacity or on-demand requests |

| Amazon S3 | Evidence storage | Storage, requests, and data transfer |

| Amazon SNS | Notifications | Published messages and delivery type |

| CloudWatch | Monitoring and logging | Log ingestion, storage, and metrics |



\## 3. Cost Optimization Strategy



\### Lambda

\- Keep execution time efficient.

\- Avoid unnecessary invocations.

\- Select appropriate memory allocation.

\- Review CloudWatch logs regularly.



\### API Gateway

\- Avoid unnecessary API requests.

\- Apply authentication and request controls.

\- Monitor request volume.



\### SQS

\- Use batch processing where appropriate.

\- Avoid excessive polling.

\- Configure dead-letter queue monitoring.



\### DynamoDB

\- Select suitable billing mode.

\- Avoid unnecessary scans.

\- Use partition keys and indexes effectively.

\- Review storage and request consumption.



\### S3

\- Avoid unnecessary evidence duplication.

\- Apply lifecycle policies where appropriate.

\- Review storage retention requirements.



\### SNS

\- Avoid duplicate notifications.

\- Publish only meaningful incident events.



\### CloudWatch

\- Set suitable log retention.

\- Avoid excessive custom metrics.

\- Review alarms and dashboards.



\## 4. Development Cost Controls



During development:



\- Prefer local unit testing.

\- Use mocked AWS services for automated tests.

\- Avoid deploying unused infrastructure.

\- Inspect Terraform plans before applying.

\- Delete temporary resources when no longer required.

\- Monitor AWS Billing and Cost Explorer.



\## 5. Cost Safety



CloudSentinel is designed to support controlled incident analysis.



Its current recovery workflow does not automatically execute remediation actions. This reduces the risk of unintended infrastructure modifications, although it does not eliminate the normal operating costs of AWS services.



\## 6. Cost Estimation Limitations



No fixed monthly cost is claimed in this document.



A reliable estimate requires:

\- AWS region.

\- Expected incident volume.

\- Lambda execution duration.

\- DynamoDB read/write consumption.

\- S3 storage volume.

\- API request volume.

\- Logging and monitoring configuration.



Use the AWS Pricing Calculator for estimates and AWS Billing for actual charges.



\## 7. References



\- AWS Pricing: https://aws.amazon.com/pricing/

\- AWS Pricing Calculator: https://calculator.aws/

\- AWS Cost Management: https://aws.amazon.com/aws-cost-management/



