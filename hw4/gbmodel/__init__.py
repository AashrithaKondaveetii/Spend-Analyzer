model_backend = 'datastore'

if model_backend == 'datastore':
    from .model_datastore import SongModel
else:
    raise ValueError("No appropriate backend configured.")

appmodel = SongModel()

def get_model():
    return appmodel
