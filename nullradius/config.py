from dataclasses import dataclass
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def load_env(path=None):
    path = Path(path or ROOT / '.env')
    if path.exists():
        for raw in path.read_text().splitlines():
            line = raw.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            key, value = line.split('=', 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

@dataclass(frozen=True)
class Config:
    data: Path
    token: str
    api_key: str = ''
    model: str = ''
    host: str = '127.0.0.1'
    port: int = 8080
    image: str = 'nullradius-sandbox:0.2'
    execution_seconds: int = 12
    inference_seconds: int = 45
    output_bytes: int = 32768
    public_demo: bool = False
    daily_public_runs: int = 120
    reviewer_token: str = ''
    daily_reviewer_runs: int = 10
    max_runs: int = 500

    @classmethod
    def from_env(cls):
        load_env()
        token = os.getenv('NULLRADIUS_TOKEN', '')
        if len(token) < 32:
            raise ValueError('Run python3 -m nullradius init first; NULLRADIUS_TOKEN must have at least 32 characters.')
        reviewer=os.getenv('NULLRADIUS_REVIEWER_TOKEN','')
        if reviewer and (len(reviewer)<32 or reviewer==token):raise ValueError('Reviewer token must be distinct and at least 32 characters.')
        return cls(reviewer_token=reviewer,data=Path(os.getenv('NULLRADIUS_DATA', str(ROOT / 'data'))).resolve(),
                   token=token, api_key=os.getenv('VULTR_INFERENCE_API_KEY', ''),
                   model=os.getenv('VULTR_MODEL', ''), host=os.getenv('NULLRADIUS_HOST', '127.0.0.1'),
                   port=int(os.getenv('NULLRADIUS_PORT', '8080')),
                   image=os.getenv('NULLRADIUS_IMAGE', 'nullradius-sandbox:0.2'),
                   public_demo=os.getenv('NULLRADIUS_PUBLIC_DEMO', '0') == '1')
