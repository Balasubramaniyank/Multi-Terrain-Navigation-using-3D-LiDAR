#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};


#[link(name = "kindr_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__kindr_msgs__msg__VectorAtPosition() -> *const std::ffi::c_void;
}

#[link(name = "kindr_msgs__rosidl_generator_c")]
extern "C" {
    fn kindr_msgs__msg__VectorAtPosition__init(msg: *mut VectorAtPosition) -> bool;
    fn kindr_msgs__msg__VectorAtPosition__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<VectorAtPosition>, size: usize) -> bool;
    fn kindr_msgs__msg__VectorAtPosition__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<VectorAtPosition>);
    fn kindr_msgs__msg__VectorAtPosition__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<VectorAtPosition>, out_seq: *mut rosidl_runtime_rs::Sequence<VectorAtPosition>) -> bool;
}

// Corresponds to kindr_msgs__msg__VectorAtPosition
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]

/// Vector type definition (based on Kindr definitions)

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct VectorAtPosition {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::rmw::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub type_: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub name: rosidl_runtime_rs::String,

    /// Frame defined in header
    pub vector: geometry_msgs::msg::rmw::Vector3,

    /// Point of origin of the vector
    pub position: geometry_msgs::msg::rmw::Point,

    /// If empty same as vector frame
    pub position_frame_id: rosidl_runtime_rs::String,

}

impl VectorAtPosition {

    // This constant is not documented.
    #[allow(missing_docs)]
    pub const TYPE_TYPELESS: u8 = 0;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const TYPE_JERK: u8 = 6;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const TYPE_ACCELERATION: u8 = 7;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const TYPE_VELOCITY: u8 = 8;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const TYPE_POSITION: u8 = 9;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const TYPE_FORCE: u8 = 10;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const TYPE_MOMEMTUM: u8 = 11;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const TYPE_ANGULAR_JERK: u8 = 12;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const TYPE_ANGULAR_ACCELERATION: u8 = 13;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const TYPE_ANGULAR_VELOCITY: u8 = 14;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const TYPE_TORQUE: u8 = 16;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const TYPE_ANGULAR_MOMEMTUM: u8 = 17;

}


impl Default for VectorAtPosition {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !kindr_msgs__msg__VectorAtPosition__init(&mut msg as *mut _) {
        panic!("Call to kindr_msgs__msg__VectorAtPosition__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for VectorAtPosition {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { kindr_msgs__msg__VectorAtPosition__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { kindr_msgs__msg__VectorAtPosition__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { kindr_msgs__msg__VectorAtPosition__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for VectorAtPosition {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for VectorAtPosition where Self: Sized {
  const TYPE_NAME: &'static str = "kindr_msgs/msg/VectorAtPosition";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__kindr_msgs__msg__VectorAtPosition() }
  }
}


