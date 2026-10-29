# GEUL과의 관계 (미결정)

> 이 문서는 미확정 메모다. 명세의 SSOT는 [geul.org 문법](https://geul.org/ko/grammar/)이다.

이 코드북은 패킷 형식과 상관없는 동사 코드 표다. 동사 서술의 참여자·한정자 패턴은 아직 설계하지 않았다.

GEUL 레코드는 TAG WORD `000K KLLL LCCC CCCC`로 시작한다. `KK`는 Kind(Reference·Value·Edge·Meta), `LLLL`은 전체 WORD 수 − 1, `CCCCCCC`는 Codec이다([레코드와 TAG WORD](https://geul.org/ko/grammar/record/)).

동사 서술은 서술 Edge의 두 Codec이 맡는다([Edge](https://geul.org/ko/grammar/edge/)).

| Codec | 이름 | TAG WORD |
|---|---|---|
| `0x08` | VERB-SHORT | `0001 0LLL L000 1000` |
| `0x09` | VERB | `0001 0LLL L000 1001` |

- 모든 Edge처럼 Payload 첫 요소는 Edge Id(LOCAL Reference)다.
- **VERB-SHORT·VERB의 레이아웃은 아직 명세에 없다.** 번호와 이름만 배정되어 있다. 그래서 16비트 동사 코드가 어디에 어떤 모양으로 들어가는지도 정해지지 않았다.

## 동사 코드를 싣는 방법 후보

명세가 이미 정한 수단으로는 다음 후보가 있다. 어느 것도 확정이 아니다.

1. **GEUL-SIDX Reference**([GEUL-SIDX](https://geul.org/ko/grammar/reference/geul-sidx/)). 의미가 가까우면 값이 가까운 식별자라 이 코드북의 성격과 맞다. 다만 GEUL-SIDX의 폭은 미정이고 동사 코드가 SIDX 공간의 어디에 놓일지도 정해지지 않았다.
2. **코드북 문서의 LOCAL ID**([LOCAL](https://geul.org/ko/grammar/reference/local/)). 코드북을 GEUL 문서로 공표하고 다른 문서가 `EXTERNAL-ISSUER-*`·`EXTERNAL-POINTER-*`로 가리킨다. 다만 LOCAL ID `0`은 배정하지 않으므로 `0x0000`을 그대로 쓸 수 없고, LOCAL ID의 대소에는 의미가 없어 "가까운 코드 = 가까운 뜻"이 명세 밖 약속이 된다.
3. **VERB 레이아웃의 날값 필드.** VERB·VERB-SHORT를 DECLARE·FIELD로 선언할 때 동사 코드를 1 WORD 날값 필드로 둔다. 레이아웃이 정해져야 쓸 수 있다.

## 라이선스 주의

이 코드북의 synset 이름·뜻풀이·계층은 WordNet 3.0 파생이라 CC0가 아니다. GEUL의 CC0 공개 산출물(명세, 어휘 레지스트리 등)에 이 코드북의 WordNet 파생 내용을 넣지 않는다. 우리 것(16비트 코드, Primitive·Sub-primitive 분류)만 CC0다([NOTICE](../NOTICE)).
