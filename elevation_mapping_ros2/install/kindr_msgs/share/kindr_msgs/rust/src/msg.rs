#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};



// Corresponds to kindr_msgs__msg__VectorAtPosition
/// Vector type definition (based on Kindr definitions)

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct VectorAtPosition {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub type_: u8,


    // This member is not documented.
    #[allow(missing_docs)]
    pub name: std::string::String,

    /// Frame defined in header
    pub vector: geometry_msgs::msg::Vector3,

    /// Point of origin of the vector
    pub position: geometry_msgs::msg::Point,

    /// If empty same as vector frame
    pub position_frame_id: std::string::String,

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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::VectorAtPosition::default())
  }
}

impl rosidl_runtime_rs::Message for VectorAtPosition {
  type RmwMsg = super::msg::rmw::VectorAtPosition;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Owned(msg.header)).into_owned(),
        type_: msg.type_,
        name: msg.name.as_str().into(),
        vector: geometry_msgs::msg::Vector3::into_rmw_message(std::borrow::Cow::Owned(msg.vector)).into_owned(),
        position: geometry_msgs::msg::Point::into_rmw_message(std::borrow::Cow::Owned(msg.position)).into_owned(),
        position_frame_id: msg.position_frame_id.as_str().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Borrowed(&msg.header)).into_owned(),
      type_: msg.type_,
        name: msg.name.as_str().into(),
        vector: geometry_msgs::msg::Vector3::into_rmw_message(std::borrow::Cow::Borrowed(&msg.vector)).into_owned(),
        position: geometry_msgs::msg::Point::into_rmw_message(std::borrow::Cow::Borrowed(&msg.position)).into_owned(),
        position_frame_id: msg.position_frame_id.as_str().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      header: std_msgs::msg::Header::from_rmw_message(msg.header),
      type_: msg.type_,
      name: msg.name.to_string(),
      vector: geometry_msgs::msg::Vector3::from_rmw_message(msg.vector),
      position: geometry_msgs::msg::Point::from_rmw_message(msg.position),
      position_frame_id: msg.position_frame_id.to_string(),
    }
  }
}


