// SPDX-License-Identifier: GPL-2.0-or-later OR LGPL-3.0-or-later
//! Experimental, dependency-free allocation planner. No GPU execution or memory sharing.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Device {
    pub id: u32,
    pub budget: u64,
    pub used: u64,
    pub compatible: bool,
}

/// Select one compatible device with enough free budget for an indivisible resource.
/// Prefer the most free capacity, breaking ties by the lowest device ID.
pub fn select(devices: &[Device], bytes: u64) -> Option<u32> {
    if bytes == 0 { return None; }
    devices.iter()
        .filter(|d| d.compatible && d.used <= d.budget && d.budget - d.used >= bytes)
        .max_by_key(|d| (d.budget - d.used, std::cmp::Reverse(d.id)))
        .map(|d| d.id)
}

#[cfg(test)]
mod tests {
    use super::*;
    fn device(id: u32, budget: u64, used: u64, compatible: bool) -> Device {
        Device { id, budget, used, compatible }
    }
    #[test]
    fn prefers_capacity() {
        assert_eq!(select(&[device(1, 4, 0, true), device(2, 2, 0, true)], 2), Some(1));
    }
    #[test]
    fn never_pools_indivisible_allocations() {
        assert_eq!(select(&[device(1, 4, 0, true), device(2, 2, 0, true)], 5), None);
    }
    #[test]
    fn rejects_invalid_and_incompatible() {
        assert_eq!(select(&[device(1, 4, 5, true), device(2, 8, 0, false)], 1), None);
    }
    #[test]
    fn deterministic_tie() {
        assert_eq!(select(&[device(2, 4, 0, true), device(1, 4, 0, true)], 4), Some(1));
    }
    #[test]
    fn zero_and_empty() {
        assert_eq!(select(&[device(1, 4, 0, true)], 0), None);
        assert_eq!(select(&[], 1), None);
    }
}
