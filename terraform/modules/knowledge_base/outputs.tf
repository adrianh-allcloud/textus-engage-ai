output "knowledge_base_id" {
  value = aws_bedrockagent_knowledge_base.this.id
}

output "knowledge_base_arn" {
  value = aws_bedrockagent_knowledge_base.this.arn
}

output "data_source_id" {
  value = aws_bedrockagent_data_source.textus_docs.data_source_id
}

output "collection_arn" {
  value = aws_opensearchserverless_collection.this.arn
}
