import imagehash
from PIL import Image
import io
from typing import List, Dict, Any, Optional
from schemas.comparison import ImageDifference, BoundingBox
from utils.logger import logger

class ImageComparator:
    def __init__(self, hash_threshold: int = 5):
        self.hash_threshold = hash_threshold

    def _get_image_hash(self, image_bytes: bytes) -> imagehash.ImageHash:
        img = Image.open(io.BytesIO(image_bytes))
        return imagehash.phash(img)

    def compare(self, images1: List[Dict[str, Any]], images2: List[Dict[str, Any]]) -> List[ImageDifference]:
        results = []
        
        # Pre-calculate hashes for all images
        for img in images1:
            img["hash"] = self._get_image_hash(img["image_bytes"])
        for img in images2:
            img["hash"] = self._get_image_hash(img["image_bytes"])

        matched_v2_indices = set()

        for i, img1 in enumerate(images1):
            found_match = False
            
            # 1. Look for Exact/Moved match (Same Hash)
            for j, img2 in enumerate(images2):
                if j in matched_v2_indices:
                    continue
                
                hash_diff = img1["hash"] - img2["hash"]
                
                if hash_diff <= self.hash_threshold:
                    found_match = True
                    matched_v2_indices.add(j)
                    
                    bbox1 = img1["bbox"]
                    bbox2 = img2["bbox"]
                    
                    # Check if position changed
                    # bbox format: (x0, y0, x1, y1)
                    moved = any(abs(bbox1[k] - bbox2[k]) > 1.0 for k in range(4))
                    
                    results.append(ImageDifference(
                        image_id=f"img_v1_{i}_v2_{j}",
                        diff_type="moved" if moved else "exactly_the_same",
                        original_position=BoundingBox(x0=bbox1[0], y0=bbox1[1], x1=bbox1[2], y1=bbox1[3]),
                        new_position=BoundingBox(x0=bbox2[0], y0=bbox2[1], x1=bbox2[2], y1=bbox2[3]),
                        similarity_score=float(100 - (hash_diff * 1.5)) # Rough similarity %
                    ))
                    break
            
            if not found_match:
                # 2. Look for Modified match (Same position, different hash)
                for j, img2 in enumerate(images2):
                    if j in matched_v2_indices:
                        continue
                    
                    bbox1 = img1["bbox"]
                    bbox2 = img2["bbox"]
                    
                    same_pos = all(abs(bbox1[k] - bbox2[k]) < 5.0 for k in range(4))
                    if same_pos:
                        found_match = True
                        matched_v2_indices.add(j)
                        results.append(ImageDifference(
                            image_id=f"img_v1_{i}_view_v2_{j}",
                            diff_type="modified",
                            original_position=BoundingBox(x0=bbox1[0], y0=bbox1[1], x1=bbox1[2], y1=bbox1[3]),
                            new_position=BoundingBox(x0=bbox2[0], y0=bbox2[1], x1=bbox2[2], y1=bbox2[3]),
                            similarity_score=float(100 - (img1["hash"] - img2["hash"]) * 1.5)
                        ))
                        break

            if not found_match:
                # 3. If still no match -> Removed
                bbox1 = img1["bbox"]
                results.append(ImageDifference(
                    image_id=f"img_v1_{i}",
                    diff_type="removed",
                    original_position=BoundingBox(x0=bbox1[0], y0=bbox1[1], x1=bbox1[2], y1=bbox1[3]),
                    new_position=None
                ))

        # 4. Remaining in v2 -> Added
        for j, img2 in enumerate(images2):
            if j not in matched_v2_indices:
                bbox2 = img2["bbox"]
                results.append(ImageDifference(
                    image_id=f"img_v2_{j}",
                    diff_type="added",
                    original_position=None,
                    new_position=BoundingBox(x0=bbox2[0], y0=bbox2[1], x1=bbox2[2], y1=bbox2[3])
                ))

        return results
