# News Data Pipeline 배포 가이드

이 문서는 News Data Pipeline을 Kubernetes CronJob으로 배포하는 방법을 설명합니다.

## 📋 사전 요구사항

- Docker 및 Docker BuildX
- Kubernetes 클러스터 (1.25+)
- kubectl CLI 도구
- 적절한 네임스페이스 및 권한

## 🚀 빠른 시작

### 1. 환경 변수 설정

```bash
# Docker 레지스트리 설정
export DOCKER_REGISTRY=repo.iris.tools/graphio-dev
export IMAGE_TAG=latest

# Kubernetes 네임스페이스
export K8S_NAMESPACE=iris-graphio
```

### 2. Docker 이미지 빌드 및 푸시

```bash
# 이미지 빌드
make docker-build

# 이미지 푸시
make docker-push

# 또는 한 번에
make docker-push
```

### 3. Kubernetes 리소스 배포

#### Step 1: Secret 생성 (민감 정보)

**방법 A: kubectl 명령어 사용 (권장)**

```bash
kubectl create secret generic news-pipeline-secret \
  --namespace=iris-graphio \
  --from-literal=DATABASE_PASSWORD='your-db-password' \
  --from-literal=OPENAI_API_KEY='sk-your-openai-api-key'
```

**방법 B: YAML 파일 수정 후 적용**

1. `k8s/secret.yaml` 파일을 열어 실제 값으로 수정
2. 적용: `kubectl apply -f k8s/secret.yaml`

⚠️ **보안 주의**: Secret 파일을 Git에 커밋하지 마세요!

#### Step 2: ConfigMap 및 CronJob 배포

```bash
# ConfigMap, Secret, CronJob 모두 배포
make k8s-deploy

# 또는 개별 배포
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/cronjob.yaml
```

#### Step 3: 배포 확인

```bash
# 상태 확인
make k8s-status

# 또는
kubectl get cronjobs -n iris-graphio
kubectl get jobs -n iris-graphio -l app=news-data-pipeline
```

## 📊 모니터링 및 관리

### 상태 확인

```bash
# CronJob, Job, Pod 상태 확인
make k8s-status
```

### 로그 확인

```bash
# 최신 Job 로그 확인
make k8s-logs

# 특정 Pod 로그 확인
kubectl logs -n iris-graphio <pod-name>
```

### 수동 테스트 실행

```bash
# CronJob 스케줄을 기다리지 않고 즉시 실행
make k8s-test

# 로그 확인
make k8s-logs
```

## 🔧 설정 변경

### ConfigMap 수정

```bash
# 1. ConfigMap 파일 수정
vim k8s/configmap.yaml

# 2. 적용
kubectl apply -f k8s/configmap.yaml

# 3. 다음 CronJob 실행 시 자동 반영됨
```

### Secret 수정

```bash
# Secret 재생성
kubectl delete secret news-pipeline-secret -n iris-graphio 
kubectl create secret generic news-pipeline-secret \
  --namespace=iris-graphio \
  --from-literal=DATABASE_PASSWORD='new-password' \
  --from-literal=OPENAI_API_KEY='new-api-key'
```

### CronJob 스케줄 변경

```bash
# 1. k8s/cronjob.yaml의 spec.schedule 수정
# 예: "0 2 * * *" (매일 오전 2시)

# 2. 적용
kubectl apply -f k8s/cronjob.yaml
```

## 🔄 스케줄 예시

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

## 🗑️ 삭제

### 모든 리소스 삭제

```bash
make k8s-delete
```

### 개별 삭제

```bash
kubectl delete cronjob news-data-pipeline -n iris-graphio
kubectl delete configmap news-pipeline-config -n iris-graphio
kubectl delete secret news-pipeline-secret -n iris-graphio
```

## 🐛 문제 해결

### Job이 시작되지 않는 경우

```bash
# CronJob 상세 정보 확인
kubectl describe cronjob news-data-pipeline -n iris-graphio 

# 이벤트 확인
kubectl get events -n iris-graphio --field-selector involvedObject.name=news-data-pipeline
```

### Pod가 실패하는 경우

```bash
# Pod 상태 확인
kubectl get pods -n iris-graphio -l app=news-data-pipeline

# Pod 상세 정보
kubectl describe pod <pod-name> -n iris-graphio 

# 로그 확인
kubectl logs <pod-name> -n iris-graphio 

# 이전 컨테이너 로그 (재시작된 경우)
kubectl logs <pod-name> -n iris-graphio --previous
```

### ConfigMap/Secret이 반영되지 않는 경우

- ConfigMap/Secret 변경사항은 **다음 Job 실행 시** 반영됩니다
- 즉시 테스트하려면: `make k8s-test`

## 📝 Makefile 명령어 요약

### Docker 관련

```bash
make docker-build     # Docker 이미지 빌드
make docker-push      # Docker 이미지 푸시 (빌드 포함)
make docker-run       # 로컬에서 Docker 컨테이너 실행
```

### 개발 관련

```bash
make install          # 프로덕션 의존성 설치
make install-dev      # 개발 의존성 설치
make test             # 테스트 실행
make run              # 로컬에서 애플리케이션 실행
make clean            # 빌드 아티팩트 정리
```

## 📚 추가 문서

- [Kubernetes CronJob 상세 가이드](k8s/README.md)
- [Dockerfile 설명](Dockerfile)
- [프로젝트 README](README.md)

## 🔐 보안 권장사항

1. **Secret 관리**
   - Production 환경에서는 Sealed Secrets, External Secrets Operator 또는 Vault 사용
   - Secret YAML 파일을 Git에 커밋하지 않기

2. **이미지 보안**
   - 정기적인 이미지 취약점 스캔
   - 최소 권한 원칙 (비루트 사용자 실행)

3. **네트워크 보안**
   - NetworkPolicy로 필요한 통신만 허용
   - TLS 사용

4. **리소스 제한**
   - CPU/메모리 제한 설정
   - Pod Security Standards 적용

## 📞 지원

문제가 발생하면:
1. 로그 확인: `make k8s-logs`
2. 상태 확인: `make k8s-status`
3. 이벤트 확인: `kubectl get events -n iris-graphio`

---

**작성자**: jblim@mobigen.com  
**최종 수정일**: 2025-10-13