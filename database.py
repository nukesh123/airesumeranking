"""
MongoDB Database Handler with Motor (Async)
"""
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING, DESCENDING
from typing import Optional, List, Dict, Any
from datetime import datetime
import os
from bson import ObjectId

class Database:
    def __init__(self):
        self.client = None
        self.db = None
        self.mongodb_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        self.db_name = os.getenv("DB_NAME", "resume_optimizer")
    
    async def connect(self):
        """Connect to MongoDB"""
        self.client = AsyncIOMotorClient(self.mongodb_url)
        self.db = self.client[self.db_name]
        
        # Create indexes
        await self.db.users.create_index("email", unique=True)
        await self.db.analyses.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    
    async def close(self):
        """Close database connection"""
        if self.client:
            self.client.close()
    
    # ============== USER OPERATIONS ==============
    
    async def create_user(self, user_data: Dict) -> str:
        """Create a new user"""
        result = await self.db.users.insert_one(user_data)
        return str(result.inserted_id)
    
    async def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email"""
        user = await self.db.users.find_one({"email": email})
        if user:
            user["_id"] = str(user["_id"])
        return user
    
    async def get_user_by_id(self, user_id: str) -> Optional[Dict]:
        """Get user by ID"""
        try:
            user = await self.db.users.find_one({"_id": ObjectId(user_id)})
            if user:
                user["_id"] = str(user["_id"])
            return user
        except:
            return None
    
    async def update_user(self, user_id: str, update_data: Dict) -> bool:
        """Update user data"""
        result = await self.db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": update_data}
        )
        return result.modified_count > 0
    
    async def increment_analysis_count(self, user_id: str):
        """Increment user's analysis count"""
        await self.db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$inc": {"analyses_count": 1}}
        )
    
    # ============== ANALYSIS OPERATIONS ==============
    
    async def save_analysis(self, analysis_data: Dict) -> str:
        """Save analysis result"""
        result = await self.db.analyses.insert_one(analysis_data)
        return str(result.inserted_id)
    
    async def get_user_analyses(self, user_id: str, limit: int = 10) -> List[Dict]:
        """Get user's analysis history"""
        cursor = self.db.analyses.find(
            {"user_id": user_id}
        ).sort("created_at", DESCENDING).limit(limit)
        
        analyses = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            analyses.append(doc)
        return analyses
    
    async def get_analysis_by_id(self, analysis_id: str) -> Optional[Dict]:
        """Get specific analysis"""
        analysis = await self.db.analyses.find_one({"_id": ObjectId(analysis_id)})
        if analysis:
            analysis["_id"] = str(analysis["_id"])
        return analysis
    
    # ============== GAMIFICATION ==============
    
    async def get_user_progress(self, user_id: str) -> Dict:
        """Get user's gamification progress"""
        user = await self.get_user_by_id(user_id)
        if not user:
            return {"level": "Beginner", "points": 0, "analyses_count": 0}
        
        analyses_count = user.get("analyses_count", 0)
        
        # Calculate level based on analyses count
        if analyses_count >= 50:
            level = "Expert"
            points = analyses_count * 20
        elif analyses_count >= 20:
            level = "Pro"
            points = analyses_count * 15
        elif analyses_count >= 5:
            level = "Intermediate"
            points = analyses_count * 10
        else:
            level = "Beginner"
            points = analyses_count * 5
        
        return {
            "level": level,
            "points": points,
            "analyses_count": analyses_count,
            "badges": self._calculate_badges(analyses_count)
        }
    
    def _calculate_badges(self, count: int) -> List[Dict]:
        """Calculate earned badges"""
        badges = []
        if count >= 1:
            badges.append({"name": "First Analysis", "icon": "🎯", "earned": True})
        if count >= 5:
            badges.append({"name": "Getting Started", "icon": "🚀", "earned": True})
        if count >= 10:
            badges.append({"name": "Resume Warrior", "icon": "⚔️", "earned": True})
        if count >= 25:
            badges.append({"name": "Career Expert", "icon": "💎", "earned": True})
        if count >= 50:
            badges.append({"name": "Resume Master", "icon": "👑", "earned": True})
        return badges

# Global database instance
db = Database()