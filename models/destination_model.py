class DestinationModel:
    """
    Model Layer:
    This represents the structure of destination data.
    Later, this will be connected to MongoDB collections.
    """

    def __init__(
        self,
        name,
        location,
        category,
        entry_fee_local=None,
        entry_fee_foreign=None,
        opening_hours=None,
        best_time=None,
        description=None,
        tips=None
    ):
        self.name = name
        self.location = location
        self.category = category
        self.entry_fee_local = entry_fee_local
        self.entry_fee_foreign = entry_fee_foreign
        self.opening_hours = opening_hours
        self.best_time = best_time
        self.description = description
        self.tips = tips or []

    def to_dictionary(self):
        return {
            "name": self.name,
            "location": self.location,
            "category": self.category,
            "entry_fee_local": self.entry_fee_local,
            "entry_fee_foreign": self.entry_fee_foreign,
            "opening_hours": self.opening_hours,
            "best_time": self.best_time,
            "description": self.description,
            "tips": self.tips
        }