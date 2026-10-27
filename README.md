# GEUL 동사 16비트 코드북

동사 하나에 16비트 코드 하나를 주는 코드북이다. 지금 판은 WordNet 3.0 동사 synset 13,767개로 만든 임시판이다(아래 계획).

## 동사 계층

```
10 Primitive (최상위 의미 범주)
 ├── BE          ├── PERCEIVE    ├── FEEL
 ├── THINK       ├── CHANGE      ├── CAUSE
 ├── MOVE        ├── COMMUNICATE ├── TRANSFER
 └── SOCIAL
  → 68 Sub-primitive (중간 분류)
    → 559 Root (WordNet에서 상위어가 없는 동사)
      → 13,767 동사 (Root와 그 하위어 전체)
```

## 코드 배정

```
[Sub-primitive prefix 4~8비트][Sub-primitive 안 DFS 순번 12~8비트] = 16비트
```

- Sub-primitive마다 prefix로 정렬된 구간을 하나씩 준다. 동사가 많은 Sub-primitive일수록 prefix가 짧다(4비트 4개, 5비트 4개, 6비트 8개, 7비트 16개, 8비트 36개). 표는 `artifacts/json/primitive-map.json`.
- 구간 안에서는 Root마다 동사 트리를 DFS pre-order로 번호 매긴다. Root가 먼저 오고 하위어가 뒤따른다. 그래서 코드가 가까우면 뜻도 가깝다.
- 13,767개 코드는 모두 유일하다. 쓴 범위는 `0x0000`(change.v.01)~`0xC302`이고, 구간 사이 빈자리와 `0xC400`~`0xFFFF`는 비어 있다.

| Sub-primitive | prefix | 구간 시작 | 동사 수 |
|---|---|---|---|
| CHANGE-TRANSFORM | `0000` | `0x0000` | 3,063 |
| CAUSE-USE | `0001` | `0x1000` | 1,358 |
| MOVE-DISPLACE | `0010` | `0x2000` | 1,025 |
| MOVE-GO | `0011` | `0x3000` | 942 |
| … | | | |
| MOVE-FOLLOW | `11000011` | `0xC300` | 3 |

최종 산출물 `artifacts/verb_bits.json`의 한 항목:

```json
{
  "id": "accelerate.v.02",
  "definition": "cause to move faster",
  "root": "change.v.01",
  "sub_primitive": "CHANGE-TRANSFORM",
  "verb_code": "0000000000000001"
}
```

## GEUL v1과의 관계

예전 설계의 Verb Edge 패킷(Tiny·Short·Full, prefix 비트, 참여자·한정자 패턴)은 없어졌다. 이 코드북은 이제 패킷 형식과 상관없는 동사 코드 표다.

GEUL v1의 레코드는 TAG WORD `000K KLLL LCCC CCCC`로 시작한다. `KK`는 Kind(Reference·Value·Edge·Meta), `LLLL`은 전체 WORD 수 − 1, `CCCCCCC`는 Codec이다([레코드와 TAG WORD](https://geul.org/ko/grammar/record/)).

동사 서술은 서술 Edge의 두 Codec이 맡는다([Edge](https://geul.org/ko/grammar/edge/)).

| Codec | 이름 | TAG WORD |
|---|---|---|
| `0x08` | VERB-SHORT | `0001 0LLL L000 1000` |
| `0x09` | VERB | `0001 0LLL L000 1001` |

- 모든 Edge처럼 Payload 첫 요소는 Edge Id(LOCAL Reference, `0x0088` + ID)다.
- **VERB-SHORT·VERB의 레이아웃은 아직 명세에 없다.** 번호와 이름만 배정되어 있다. 그래서 16비트 동사 코드가 어디에 어떤 모양으로 들어가는지도 정해지지 않았다.

### 미결정: 동사 코드를 싣는 방법

명세가 이미 정한 수단으로는 다음 후보가 있다. 어느 것도 확정이 아니다.

1. **GEUL-SIDX Reference**([GEUL-SIDX](https://geul.org/ko/grammar/reference/geul-sidx/)). 의미가 가까우면 값이 가까운 식별자라 이 코드북의 성격과 맞다. 1 WORD로 실으면 `0x0098` + 코드(예: accelerate.v.02 → `0098 0001`)가 된다. 다만 GEUL-SIDX의 폭은 미정이고(4 WORD·16 WORD 검토 중) 동사 코드가 SIDX 공간의 어디에 놓일지도 정해지지 않았다.
2. **코드북 문서의 LOCAL ID**([LOCAL](https://geul.org/ko/grammar/reference/local/)). 코드북을 `DOC-ID`가 있는 GEUL 문서로 공표하고 다른 문서가 `EXTERNAL-ISSUER-*`·`EXTERNAL-POINTER-*`로 가리킨다. 다만 LOCAL ID `0`은 배정하지 않으므로 `0x0000`을 그대로 쓸 수 없고, LOCAL ID의 대소에는 의미가 없어 "가까운 코드 = 가까운 뜻"이 명세 밖 약속이 된다.
3. **VERB 레이아웃의 날값 필드.** VERB·VERB-SHORT를 DECLARE·FIELD로 선언할 때 동사 코드를 1 WORD 날값 필드로 둔다. 레이아웃이 정해져야 쓸 수 있다.

## 프로젝트 구조

```
wordnet-verb/
├── artifacts/
│   ├── verb_bits.json       # 최종: 13,767 동사의 16비트 코드
│   ├── json/                # 중간 산출물. primitive-map.json = 68 Sub-primitive prefix 표
│   ├── codebook/            # Primitive 10개·Root 559개별 코드 목록 (README 569개)
│   ├── verbtrees/           # Root 559개의 동사 트리 (개별 JSON)
│   ├── classified/          # Primitive별 분류 결과 (10개 JSON)
│   ├── top/                 # Primitive별 상위 동사
│   ├── verbtop559/          # Root 559개 분류. primitive-map.json·sidx559.json은 옛 패킷·SIDX 설계의 비트맵
│   ├── factorize/           # LLM 기반 동사 의미소 분해
│   └── scripts/             # Python 스크립트와 SQL 스키마
└── files/
    ├── docs/                # 설계 메모
    └── history/             # 작업 기록
```

`files/`와 `verbtop559/`에는 옛 설계 기록이 남아 있다. GEUL 인코딩의 기준은 GEUL v1 명세다.

## 기술 스택

- Python 3.12+
- PostgreSQL (ltree 확장)
- NLTK (WordNet)

## 관련 저장소

| 저장소 | 설명 |
|---|---|
| [geul-dev](https://github.com/geul-org/geul-dev) | GEUL v1 명세 |
| [gogeul](https://github.com/geul-org/gogeul) | GEUL Go 라이브러리와 `geul` CLI |
| [sidx](https://github.com/geul-org/sidx) | 의미가 가까울수록 번호가 가까운 SIDX 배정 |

## 계획

- 지금 코드북은 WordNet 3.0 동사 synset을 바탕으로 만든 임시판이다.
- 차후 WordNet을 완전히 배제하고, 한정자를 걸러낸 순수 동사만으로 다시 만든다. 그때 의미 기준(Primitive·Sub-primitive·Root의 정의)은 GEUL이 직접 쓰고 전부 CC0로 둔다.

## License

- 우리가 만든 것(16비트 코드와 배정 순서, Primitive·Sub-primitive 분류, Root 선정, 스크립트·문서): **CC0 1.0** — [LICENSE](LICENSE).
- WordNet 3.0에서 온 자료(synset 이름, 표제어, 뜻풀이, 상위어 계층, 동사 문형): **WordNet 3.0 License**(Princeton University) — 원문·고지·해당 파일 목록은 [NOTICE](NOTICE). 이 자료에는 CC0가 적용되지 않는다.

## Author

박준우 (mail@parkjunwoo.com)
