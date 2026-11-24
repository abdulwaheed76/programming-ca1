using HospitalManagement.Models;

namespace HospitalManagement.Services;

public class StaffManager
{
    private readonly List<Staff> _staffMembers = new();

    public void AddStaff(Staff staff)
    {
        ArgumentNullException.ThrowIfNull(staff);
        _staffMembers.Add(staff);
    }

    public IReadOnlyList<Staff> GetAllStaff()
    {
        return _staffMembers.AsReadOnly();
    }

    public bool SearchStaff(string staffId)
    {
        if (string.IsNullOrWhiteSpace(staffId))
        {
            return false;
        }

        return _staffMembers.Any(staff =>
            staff.StaffId.Equals(
                staffId.Trim(),
                StringComparison.OrdinalIgnoreCase));
    }
}