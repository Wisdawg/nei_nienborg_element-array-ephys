import os
import pathlib
from unittest.mock import patch

import datajoint as dj
from element_array_ephys import probe, ephys, ephys_report
from element_lab import lab
from element_lab.lab import Lab, Location, Project, Protocol, Source, User
from element_lab.lab import User as Experimenter

# These two upstream Elements still use the old constructor at import time.
with patch.object(dj, "schema", dj.Schema, create=True):
    from element_animal import subject
    from element_animal.subject import Subject
    from element_session import session_with_datetime as session
    from element_session.session_with_datetime import Session

# Standalone tutorial tests activate these two Elements without the workflow.
if dj.__version__.startswith("2."):
    subject.Line.definition = subject.Line.definition.replace(": boolean", ": bool")
    Session.definition = Session.definition.replace(": int\n", ": int32\n")
    Session.Attribute.definition = Session.Attribute.definition.replace(
        ": longblob", ": <blob>"
    )

custom = dj.config.get("custom", {})
db_prefix = os.getenv("DATABASE_PREFIX", custom.get("database.prefix", "test_"))


# Declare functions for retrieving data
def get_ephys_root_data_dir():
    """Retrieve ephys root data directory."""
    ephys_root_dirs = os.getenv("EPHYS_ROOT_DATA_DIR", custom.get("ephys_root_data_dir"))
    if not ephys_root_dirs:
        return None
    elif isinstance(ephys_root_dirs, (str, pathlib.Path)):
        return [ephys_root_dirs]
    elif isinstance(ephys_root_dirs, list):
        return ephys_root_dirs
    else:
        raise TypeError("`ephys_root_data_dir` must be a string, pathlib, or list")


# Activate schemas
lab.activate(db_prefix + "lab_v2")
subject.activate(db_prefix + "subject_v2", linking_module=__name__)
session.activate(db_prefix + "session_v2", linking_module=__name__)


@lab.schema
class SkullReference(dj.Lookup):
    definition = """
    skull_reference   : varchar(60)
    """
    contents = [{"skull_reference": name} for name in ("Bregma", "Lambda")]


def get_session_directory(session_key):
    session_directory = (session.SessionDirectory & session_key).fetch1("session_dir")
    return pathlib.Path(session_directory)


probe.activate(db_prefix + "probe_v2")
ephys.activate(db_prefix + "ephys_v2", linking_module=__name__)
ephys_report.activate(db_prefix + "ephys_report_v2")

probe.create_neuropixels_probe_types()


__all__ = [""]
