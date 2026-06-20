import mammos_entity
import micromagneticmodel as mm
import micromagneticdata as mdata
import ubermagtable as ut
import pyvista as pv

mm.System.m.expected_type = object


class HysteresisDriver:
    def drive(self, system, Hmin, Hmax, n):
        print(f"Would run hysteresis simulation between {Hmin} and {Hmax} in {n} steps.")


class MinDriver:
    def drive(self, system):
        print("Would run energy minimization.")


class MumagMatrixfree2Drive(mdata.Drive):
    @mdata.AbstractDrive.x.setter
    def x(self, value):
        self._x = value or "B_ext"

    @property
    def _table_path(self):
        return self.drive_path / "hystloop.csv"

    @property
    def _step_file_glob(self):
        return self.drive_path.glob("hystloop*.vtu")

    @property
    def _m0_path(self):
        raise NotImplementedError()

    def __getitem__(self, item):
        idx = self.table.data.configuration_type.iloc[item].item()
        snapshots = sorted(self._step_file_glob, key=lambda p: int(p.stem.split("_")[1]))
        m = pv.read(snapshots[idx - 1])
        m["mx"] = m["m"][:, 0]
        m["my"] = m["m"][:, 1]
        m["mz"] = m["m"][:, 2]
        return m

    @property
    def calculator_script(self):
        return next(self.drive_path.glob("*.p2")).read_text()


def read_table(filename, x=None, rename=True):
    entity_collection = mammos_entity.from_csv(filename)
    data = entity_collection.to_dataframe(include_units=False)
    units = {name: getattr(entity, "unit", "") for name, entity in entity_collection}
    return ut.Table(data, units, x="B_ext")
