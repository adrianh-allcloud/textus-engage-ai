###############################################################################
# EventBridge Custom Event Bus
###############################################################################

resource "aws_cloudwatch_event_bus" "lead_events" {
  name = "${var.project_name}-events"
}
