#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import os
import psycopg2
from pathlib import Path
from tqdm import tqdm
from typing import Dict, Optional, Tuple
from collections import OrderedDict

# PostgreSQL 연결 설정
DB_CONFIG = {
    'host': os.environ.get('PGHOST', 'localhost'),
    'port': os.environ.get('PGPORT', '5432'),
    'database': os.environ.get('PGDATABASE', 'geuldev'),
    'user': os.environ.get('PGUSER', 'postgres'),
    # 비밀번호는 libpq 표준(~/.pgpass, PG* 환경변수)으로 읽는다
}

FACTORIZED_DIR = 'geulso/factorize/factorized/'

class FrameTextUpdater:
    """JSON 파일에 frame_text와 definition을 추가하는 클래스"""
    
    def __init__(self, db_config: Dict[str, str]):
        """PostgreSQL 연결 초기화"""
        self.conn = psycopg2.connect(**db_config)
        self.frame_cache = {}  # (synset_id, frame_id) -> frame_text
        self.synset_cache = {}  # synset_id -> definition
        self.stats = {
            'total': 0,
            'updated': 0,
            'frame_not_found': 0,
            'synset_not_found': 0,
            'error': 0
        }
    
    def load_caches(self):
        """모든 verb frame과 synset definition을 미리 메모리에 로드"""
        print("데이터베이스에서 데이터 로딩 중...")
        
        # Verb frames 로드
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT synset_id, frame_id, frame_text 
                FROM wordnet_verb_frames
            """)
            for synset_id, frame_id, frame_text in cur.fetchall():
                key = (synset_id, frame_id)
                self.frame_cache[key] = frame_text
        print(f"✓ {len(self.frame_cache):,}개의 verb frame 로드 완료")
        
        # Synset definitions 로드
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT synset_id, definition 
                FROM wordnet_synsets
                WHERE pos = 'v'
            """)
            for synset_id, definition in cur.fetchall():
                self.synset_cache[synset_id] = definition if definition else ""
        print(f"✓ {len(self.synset_cache):,}개의 synset definition 로드 완료")
    
    def get_frame_text(self, synset_id: str, frame_id: int) -> Optional[str]:
        """캐시에서 frame_text 조회"""
        key = (synset_id, frame_id)
        return self.frame_cache.get(key)
    
    def get_definition(self, synset_id: str) -> Optional[str]:
        """캐시에서 definition 조회"""
        return self.synset_cache.get(synset_id)
    
    def update_json_file(self, filepath: Path) -> bool:
        """JSON 파일에 frame_text와 definition 추가"""
        try:
            # JSON 파일 읽기
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            synset_id = data.get('synset_id')
            frame_id = data.get('frame_id')
            
            if not synset_id or frame_id is None:
                self.stats['error'] += 1
                return False
            
            # 이미 필요한 필드가 모두 있으면 건너뛰기
            has_definition = 'definition' in data
            has_frame_text = 'frame_text' in data
            
            if has_definition and has_frame_text:
                self.stats['updated'] += 1
                return True
            
            # DB에서 데이터 조회
            needs_update = False
            
            if not has_definition:
                definition = self.get_definition(synset_id)
                if definition is None:
                    self.stats['synset_not_found'] += 1
                    print(f"  ⚠ definition 없음: {synset_id}")
                else:
                    needs_update = True
            else:
                definition = None
            
            if not has_frame_text:
                frame_text = self.get_frame_text(synset_id, frame_id)
                if frame_text is None:
                    self.stats['frame_not_found'] += 1
                    print(f"  ⚠ frame_text 없음: {synset_id}, frame_id={frame_id}")
                else:
                    needs_update = True
            else:
                frame_text = None
            
            # 업데이트가 필요한 경우에만 저장
            if needs_update:
                # 순서를 유지하며 필드 추가
                new_data = OrderedDict()
                for key, value in data.items():
                    new_data[key] = value
                    
                    # synset_id 바로 아래에 definition 추가
                    if key == 'synset_id' and definition is not None:
                        new_data['definition'] = definition
                    
                    # frame_id 바로 아래에 frame_text 추가
                    if key == 'frame_id' and frame_text is not None:
                        new_data['frame_text'] = frame_text
                
                # JSON 파일에 저장 (들여쓰기 유지)
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(new_data, f, indent=2, ensure_ascii=False)
                
                self.stats['updated'] += 1
                return True
            else:
                self.stats['updated'] += 1
                return True
            
        except json.JSONDecodeError as e:
            print(f"  ✗ JSON 파싱 오류: {filepath.name} - {e}")
            self.stats['error'] += 1
            return False
        except Exception as e:
            print(f"  ✗ 파일 처리 오류: {filepath.name} - {e}")
            self.stats['error'] += 1
            return False
    
    def process_directory(self, directory: str):
        """디렉토리의 모든 JSON 파일 처리"""
        dir_path = Path(directory)
        
        if not dir_path.exists():
            print(f"✗ 디렉토리를 찾을 수 없습니다: {directory}")
            return
        
        # JSON 파일 목록 가져오기
        json_files = list(dir_path.glob('*.json'))
        self.stats['total'] = len(json_files)
        
        print(f"\n총 {len(json_files):,}개의 JSON 파일 발견")
        print("="*60)
        
        # 프로그레스 바와 함께 파일 처리
        with tqdm(total=len(json_files), desc="JSON 파일 업데이트 중") as pbar:
            for filepath in json_files:
                self.update_json_file(filepath)
                pbar.update(1)
        
        print("="*60)
        print("처리 완료!")
    
    def print_stats(self):
        """최종 통계 출력"""
        print("\n========== 처리 결과 ==========")
        print(f"전체 파일: {self.stats['total']:,}개")
        print(f"업데이트 성공: {self.stats['updated']:,}개")
        print(f"frame_text 없음: {self.stats['frame_not_found']:,}개")
        print(f"definition 없음: {self.stats['synset_not_found']:,}개")
        print(f"오류: {self.stats['error']:,}개")
        print("==============================")
    
    def close(self):
        """데이터베이스 연결 종료"""
        self.conn.close()


def main():
    print("="*60)
    print("GEUL JSON 파일에 frame_text와 definition 추가")
    print("="*60)
    
    updater = FrameTextUpdater(DB_CONFIG)
    
    try:
        # 모든 데이터를 먼저 캐시에 로드 (성능 향상)
        updater.load_caches()
        
        # 디렉토리의 모든 JSON 파일 처리
        updater.process_directory(FACTORIZED_DIR)
        
        # 통계 출력
        updater.print_stats()
        
    except Exception as e:
        print(f"\n✗ 치명적 오류 발생: {e}")
        
    finally:
        updater.close()
        print("\n데이터베이스 연결 종료.")


if __name__ == "__main__":
    main()