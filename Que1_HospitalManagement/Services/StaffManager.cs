using HospitalManagement.Models;

namespace HospitalManagement.Services;

public class StaffManager
{
    // One Staff list can store Doctors, Nurses and Administrative Staff.
    private readonly List<Staff> _staffMembers = new();

    public bool AddStaff(Staff staff)
    {
        ArgumentNullException.ThrowIfNull(staff);

        // Staff IDs must be unique.
        if (SearchStaff(staff.StaffId))
        {
            return false;
        }

        _staffMembers.Add(staff);
        return true;
    }

    public IReadOnlyList<Staff> GetAllStaff()
    {
        // Return a read-only view so other classes cannot change the list.
        return _staffMembers.AsReadOnly();
    }

    public bool SearchStaff(string staffId)
    {
        return FindStaff(staffId) is not null;
    }

    public Staff? FindStaff(string staffId)
    {
        if (string.IsNullOrWhiteSpace(staffId))
        {
            return null;
        }

        // Ignore upper- and lower-case differences when comparing IDs.
        return _staffMembers.FirstOrDefault(staff =>
            staff.StaffId.Equals(
                staffId.Trim(),
                StringComparison.OrdinalIgnoreCase));
    }
}
