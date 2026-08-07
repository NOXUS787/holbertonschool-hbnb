"""Repository implementations."""

from abc import ABC, abstractmethod

from app.extensions import db
from app.models.user import User


class Repository(ABC):
    @abstractmethod
    def add(self, obj):
        pass

    @abstractmethod
    def get(self, obj_id):
        pass

    @abstractmethod
    def get_all(self):
        pass

    @abstractmethod
    def update(self, obj_id, data):
        pass

    @abstractmethod
    def delete(self, obj_id):
        pass

    @abstractmethod
    def get_by_attribute(self, attr_name, attr_value):
        pass


class InMemoryRepository(Repository):
    def __init__(self):
        self._storage = {}

    def add(self, obj):
        self._storage[obj.id] = obj
        return obj

    def get(self, obj_id):
        return self._storage.get(obj_id)

    def get_all(self):
        return list(self._storage.values())

    def update(self, obj_id, data):
        obj = self.get(obj_id)
        if obj:
            obj.update(data)
        return obj

    def delete(self, obj_id):
        return self._storage.pop(obj_id, None)

    def get_by_attribute(self, attr_name, attr_value):
        return next(
            (
                obj for obj in self._storage.values()
                if getattr(obj, attr_name, None) == attr_value
            ),
            None
        )


class SQLAlchemyRepository(Repository):
    def __init__(self, model):
        self.model = model

    def add(self, obj):
        db.session.add(obj)
        db.session.commit()
        return obj

    def get(self, obj_id):
        return db.session.get(self.model, obj_id)

    def get_all(self):
        return db.session.execute(db.select(self.model)).scalars().all()

    def update(self, obj_id, data):
        obj = self.get(obj_id)
        if not obj:
            return None
        obj.update(data)
        db.session.commit()
        return obj

    def delete(self, obj_id):
        obj = self.get(obj_id)
        if not obj:
            return None
        db.session.delete(obj)
        db.session.commit()
        return obj

    def get_by_attribute(self, attr_name, attr_value):
        if not hasattr(self.model, attr_name):
            return None
        attribute = getattr(self.model, attr_name)
        return db.session.execute(
            db.select(self.model).where(attribute == attr_value)
        ).scalar_one_or_none()


class UserRepository(SQLAlchemyRepository):
    def __init__(self):
        super().__init__(User)

    def get_user_by_email(self, email):
        if not isinstance(email, str):
            return None
        return db.session.execute(
            db.select(User).where(User.email == email.strip().lower())
        ).scalar_one_or_none()
