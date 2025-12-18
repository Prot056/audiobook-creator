"""
🎧 Audiobook Studio v3 - Asset Manager
Manages BGM and SFX assets
"""
import json
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass

from studio.config import BGM_DIR, SFX_DIR, ASSETS_DIR


@dataclass
class Asset:
    """Represents an audio asset"""
    id: str
    name: str
    asset_type: str  # "bgm" or "sfx"
    path: Path
    duration: float = 0.0
    tags: List[str] = None
    description: str = ""
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "asset_type": self.asset_type,
            "path": str(self.path),
            "duration": self.duration,
            "tags": self.tags,
            "description": self.description,
        }


class AssetManager:
    """Manages BGM and SFX assets"""
    
    def __init__(self):
        self.registry_path = ASSETS_DIR / "asset_registry.json"
        self.assets: Dict[str, Asset] = {}
        self._scan_assets()
    
    def _scan_assets(self):
        """Scan asset directories"""
        self.assets.clear()
        
        # Scan BGM
        self._scan_directory(BGM_DIR, "bgm")
        
        # Scan SFX
        self._scan_directory(SFX_DIR, "sfx")
        
        # Save registry
        self._save_registry()
    
    def _scan_directory(self, directory: Path, asset_type: str):
        """Scan a directory for audio assets"""
        if not directory.exists():
            directory.mkdir(parents=True, exist_ok=True)
            return
        
        for audio_file in directory.glob("*"):
            if audio_file.suffix.lower() in [".mp3", ".wav", ".flac", ".ogg"]:
                asset_id = audio_file.stem
                
                asset = Asset(
                    id=asset_id,
                    name=asset_id.replace("_", " ").title(),
                    asset_type=asset_type,
                    path=audio_file,
                )
                
                # Try to get duration
                try:
                    from pydub import AudioSegment
                    audio = AudioSegment.from_file(str(audio_file))
                    asset.duration = len(audio) / 1000.0  # seconds
                except:
                    pass
                
                self.assets[f"{asset_type}:{asset_id}"] = asset
    
    def _save_registry(self):
        """Save asset registry to JSON"""
        registry = {
            key: asset.to_dict() 
            for key, asset in self.assets.items()
        }
        
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.registry_path, 'w', encoding='utf-8') as f:
            json.dump(registry, f, indent=2, ensure_ascii=False)
    
    def get_asset(self, asset_type: str, asset_id: str) -> Optional[Asset]:
        """Get asset by type and ID"""
        key = f"{asset_type}:{asset_id}"
        return self.assets.get(key)
    
    def get_bgm(self, asset_id: str) -> Optional[Asset]:
        """Get BGM asset by ID"""
        return self.get_asset("bgm", asset_id)
    
    def get_sfx(self, asset_id: str) -> Optional[Asset]:
        """Get SFX asset by ID"""
        return self.get_asset("sfx", asset_id)
    
    def list_bgm(self) -> List[Asset]:
        """List all BGM assets"""
        return [a for a in self.assets.values() if a.asset_type == "bgm"]
    
    def list_sfx(self) -> List[Asset]:
        """List all SFX assets"""
        return [a for a in self.assets.values() if a.asset_type == "sfx"]
    
    def search_by_tags(self, tags: List[str]) -> List[Asset]:
        """Search assets by tags"""
        results = []
        for asset in self.assets.values():
            if any(tag in asset.tags for tag in tags):
                results.append(asset)
        return results
    
    def add_asset(
        self,
        audio_file: Path,
        asset_type: str,
        name: Optional[str] = None,
        tags: Optional[List[str]] = None,
        description: str = ""
    ) -> Asset:
        """Add a new asset"""
        import shutil
        
        # Determine destination
        if asset_type == "bgm":
            dest_dir = BGM_DIR
        else:
            dest_dir = SFX_DIR
        
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        # Copy file
        asset_id = audio_file.stem
        dest_file = dest_dir / audio_file.name
        shutil.copy2(audio_file, dest_file)
        
        # Create asset
        asset = Asset(
            id=asset_id,
            name=name or asset_id.replace("_", " ").title(),
            asset_type=asset_type,
            path=dest_file,
            tags=tags or [],
            description=description,
        )
        
        # Get duration
        try:
            from pydub import AudioSegment
            audio = AudioSegment.from_file(str(dest_file))
            asset.duration = len(audio) / 1000.0
        except:
            pass
        
        self.assets[f"{asset_type}:{asset_id}"] = asset
        self._save_registry()
        
        return asset
    
    def refresh(self):
        """Rescan assets"""
        self._scan_assets()
    
    def get_asset_table(self) -> List[Dict]:
        """Get assets formatted for display"""
        return [
            {
                "ID": a.id,
                "Type": a.asset_type.upper(),
                "Name": a.name,
                "Duration": f"{a.duration:.1f}s" if a.duration else "-",
                "Tags": ", ".join(a.tags) if a.tags else "-",
            }
            for a in self.assets.values()
        ]


# Singleton instance
_asset_manager: Optional[AssetManager] = None

def get_asset_manager() -> AssetManager:
    """Get global asset manager instance"""
    global _asset_manager
    if _asset_manager is None:
        _asset_manager = AssetManager()
    return _asset_manager
