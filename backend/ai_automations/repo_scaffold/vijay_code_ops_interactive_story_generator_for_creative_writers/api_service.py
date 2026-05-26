from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import os

app = FastAPI(
    title="API Service",
    description="RESTful API with database integration"
)

class Item(BaseModel):
    """Data model for API items."""
    id: Optional[int] = None
    name: str
    description: Optional[str] = None
    active: bool = True

class ItemService:
    """Service layer for item operations."""
    
    def __init__(self):
        self.items = {}
        self.next_id = 1
    
    def create_item(self, item: Item) -> Item:
        """Create a new item."""
        item.id = self.next_id
        self.items[self.next_id] = item
        self.next_id += 1
        return item
    
    def get_item(self, item_id: int) -> Item:
        """Retrieve item by ID."""
        if item_id not in self.items:
            raise HTTPException(status_code=404, detail="Item not found")
        return self.items[item_id]
    
    def list_items(self, skip: int = 0, limit: int = 10) -> List[Item]:
        """List all items with pagination."""
        return list(self.items.values())[skip:skip + limit]
    
    def update_item(self, item_id: int, item_update: Item) -> Item:
        """Update an existing item."""
        if item_id not in self.items:
            raise HTTPException(status_code=404, detail="Item not found")
        item_update.id = item_id
        self.items[item_id] = item_update
        return item_update
    
    def delete_item(self, item_id: int):
        """Delete an item."""
        if item_id not in self.items:
            raise HTTPException(status_code=404, detail="Item not found")
        del self.items[item_id]

# Initialize service
service = ItemService()

@app.get("/")
def read_root():
    """API root endpoint."""
    return {"message": "API Service is running"}

@app.post("/items/", response_model=Item)
def create_item(item: Item):
    """Create a new item."""
    return service.create_item(item)

@app.get("/items/", response_model=List[Item])
def list_items(skip: int = 0, limit: int = 10):
    """List items with pagination."""
    return service.list_items(skip, limit)

@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int):
    """Get item by ID."""
    return service.get_item(item_id)

@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: int, item_update: Item):
    """Update item by ID."""
    return service.update_item(item_id, item_update)

@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    """Delete item by ID."""
    service.delete_item(item_id)
    return {"message": "Item deleted"}

@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
