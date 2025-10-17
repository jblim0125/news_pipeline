# Kubernetes 배포 가이드

## 개요

이 디렉토리에는 News Data Pipeline을 Kubernetes에서 CronJob으로 실행하기 위한 매니페스트 파일들이 포함되어 있습니다.

## 파일 구조

```
k8s/
├── README.md          # 이 파일
├── configmap.yaml     # 애플리케이션 설정 (비민감 정보)
├── secret.yaml        # 민감 정보 (DB 비밀번호, API 키)
└── cronjob.yaml       # CronJob 정의
```

## 사전 요구사항

1. Kubernetes 클러스터 (1.25 이상 권장)
2. `kubectl` CLI 도구 설치
3. 적절한 네임스페이스 및 권한
4. Docker 이미지 레지스트리 접근 권한

## 배포 단계

### 1. Docker 이미지 빌드 및 푸시

```bash
# 프로젝트 루트 디렉토리에서 실행
cd /Users/jblim/Workspace/graphio/news_pipeline

# 이미지 빌드
docker build -t your-registry/news-data-pipeline:latest .

# 이미지 푸시 (레지스트리 경로를 실제 경로로 변경)
docker push your-registry/news-data-pipeline:latest
```

### 2. 네임스페이스 생성 (선택사항)

```bash
# 전용 네임스페이스 생성
kubectl create namespace news-pipeline

# 또는 기존 네임스페이스 사용
# 모든 YAML 파일의 metadata.namespace를 해당 네임스페이스로 변경
```

### 3. Secret 생성

**방법 1: kubectl 명령어 사용 (권장)**

```bash
kubectl create secret generic news-pipeline-secret \
  --namespace=default \
  --from-literal=DATABASE_PASSWORD='your-actual-password' \
  --from-literal=OPENAI_API_KEY='sk-your-actual-api-key'
```

**방법 2: YAML 파일 사용**

```bash
# secret.yaml 파일 수정 후
kubectl apply -f k8s/secret.yaml
```

⚠️ **보안 주의사항**: 
- `secret.yaml` 파일은 Git에 커밋하지 마세요
- 프로덕션 환경에서는 Sealed Secrets, External Secrets Operator, 또는 Vault 사용을 권장합니다

### 4. ConfigMap 생성

```bash
# ConfigMap 적용
kubectl apply -f k8s/configmap.yaml
```

설정 값 확인:
- 데이터베이스 호스트/포트
- 로깅 레벨
- OpenAI 모델 설정

### 5. CronJob 배포

```bash
# cronjob.yaml 파일에서 다음 항목 수정:
# 1. spec.schedule - 실행 스케줄
# 2. spec.jobTemplate.spec.template.spec.containers[0].image - Docker 이미지 경로
# 3. metadata.namespace - 네임스페이스

# CronJob 적용
kubectl apply -f k8s/cronjob.yaml
```

## 배포 확인

### CronJob 상태 확인

```bash
# CronJob 목록 조회
kubectl get cronjobs -n default

# CronJob 상세 정보
kubectl describe cronjob news-data-pipeline -n default
```

### Job 및 Pod 확인

```bash
# Job 목록 조회
kubectl get jobs -n default -l app=news-data-pipeline

# Pod 목록 조회
kubectl get pods -n default -l app=news-data-pipeline

# Pod 로그 확인 (최신 Job)
kubectl logs -n default -l app=news-data-pipeline --tail=100 -f
```

### 수동 실행 테스트

CronJob을 즉시 실행하여 테스트:

```bash
kubectl create job --from=cronjob/news-data-pipeline news-pipeline-manual-test -n default
```

## 스케줄 예시

CronJob의 `schedule` 필드 예시:

```yaml
# 매일 오전 2시
schedule: "0 2 * * *"

# 6시간마다
schedule: "0 */6 * * *"

# 30분마다
schedule: "*/30 * * * *"

# 평일 오전 9시
schedule: "0 9 * * 1-5"

# 매주 일요일 자정
schedule: "0 0 * * 0"
```

## 설정 업데이트

### ConfigMap 업데이트

```bash
# ConfigMap 수정
kubectl edit configmap news-pipeline-config -n default

# 또는 파일 수정 후 재적용
kubectl apply -f k8s/configmap.yaml
```

⚠️ **주의**: ConfigMap 변경 사항은 다음 Job 실행 시 반영됩니다.

### Secret 업데이트

```bash
# Secret 삭제 후 재생성
kubectl delete secret news-pipeline-secret -n default
kubectl create secret generic news-pipeline-secret \
  --namespace=default \
  --from-literal=DATABASE_PASSWORD='new-password' \
  --from-literal=OPENAI_API_KEY='new-api-key'
```

## 모니터링 및 로그

### 로그 확인

```bash
# 실행 중인 Pod 로그
kubectl logs -n default -l app=news-data-pipeline -f

# 특정 Pod 로그
kubectl logs -n default <pod-name>

# 이전 실행 로그
kubectl logs -n default <pod-name> --previous
```

### 이벤트 확인

```bash
# CronJob 이벤트
kubectl get events -n default --field-selector involvedObject.name=news-data-pipeline

# 최근 이벤트 모니터링
kubectl get events -n default -w
```

## 문제 해결

### Job이 시작되지 않는 경우

```bash
# CronJob 상태 확인
kubectl describe cronjob news-data-pipeline -n default

# 스케줄 및 concurrencyPolicy 확인
# startingDeadlineSeconds 확인
```

### Pod가 실패하는 경우

```bash
# Pod 상태 확인
kubectl describe pod <pod-name> -n default

# 로그 확인
kubectl logs <pod-name> -n default

# 이전 컨테이너 로그 확인 (재시작된 경우)
kubectl logs <pod-name> -n default --previous
```

### 이미지 풀 실패

```bash
# ImagePullSecret 생성
kubectl create secret docker-registry registry-credentials \
  --docker-server=your-registry \
  --docker-username=your-username \
  --docker-password=your-password \
  --docker-email=your-email \
  -n default

# cronjob.yaml에서 imagePullSecrets 주석 해제
```

## 삭제

모든 리소스 삭제:

```bash
kubectl delete -f k8s/cronjob.yaml
kubectl delete -f k8s/configmap.yaml
kubectl delete secret news-pipeline-secret -n default
```

## 추가 개선 사항

### 1. 프로덕션 환경 설정

- **리소스 할당**: 실제 워크로드에 맞게 CPU/메모리 조정
- **네트워크 정책**: 필요한 통신만 허용
- **Pod Security Standards**: 보안 정책 강화
- **모니터링**: Prometheus + Grafana 연동
- **알림**: Slack/Email 알림 설정

### 2. 고가용성

- **다중 네임스페이스**: 개발/스테이징/프로덕션 분리
- **백업**: 설정 및 데이터 백업 전략
- **재해 복구**: 장애 대응 계획

### 3. CI/CD 통합

GitOps (ArgoCD, Flux) 또는 CI/CD 파이프라인 연동

```yaml
# GitHub Actions 예시
name: Deploy to K8s
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Kubernetes
        run: |
          kubectl apply -f k8s/
```

## 참고 자료

- [Kubernetes CronJob 문서](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/)
- [ConfigMap 문서](https://kubernetes.io/docs/concepts/configuration/configmap/)
- [Secret 관리 모범 사례](https://kubernetes.io/docs/concepts/configuration/secret/)

