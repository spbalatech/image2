from pydantic import BaseModel
from typing import List, Optional

class BoundingBox(BaseModel):
    x0: float
    y0: float
    x1: float
    y1: float

class ImageDifference(BaseModel):
    image_id: str
    diff_type: str  # modified, moved, added, removed, exactly_the_same
    original_position: Optional[BoundingBox] = None
    new_position: Optional[BoundingBox] = None
    similarity_score: Optional[float] = None

class ComparisonResponse(BaseModel):
    filename1: str
    filename2: str
    differences: List[ImageDifference]
    total_images_v1: int
    total_images_v2: int
