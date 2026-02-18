package io.github.byzatic.tessera.editors.industrial_pipeline_tessera_project_builder.config_repository;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.dataformat.yaml.YAMLFactory;
import com.fasterxml.jackson.dataformat.yaml.YAMLFactoryBuilder;
import io.github.byzatic.commons.base_exceptions.OperationIncompleteException;
import io.github.byzatic.tessera.editors.industrial_pipeline_tessera_project_builder.config_repository.dto.Config;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.yaml.snakeyaml.LoaderOptions;

import java.nio.file.Path;

class YAMLUnmarshaller {

    private final static Logger logger = LoggerFactory.getLogger(YAMLUnmarshaller.class);

    private final static ObjectMapper mapper = createMapper();

    private static ObjectMapper createMapper() {

        LoaderOptions loaderOptions = new LoaderOptions();

        // Было 3MB. Ставим разумный потолок.
        loaderOptions.setCodePointLimit(300_000_000); // ~50MB

        YAMLFactory factory = YAMLFactory.builder()
                .loaderOptions(loaderOptions)
                .build();

        return new ObjectMapper(factory);
    }

    public static Config load(Path filePath) throws OperationIncompleteException {
        try {
            logger.debug("Loading project config from {}", filePath);
            Config config = mapper.readValue(filePath.toFile(), Config.class);
            logger.debug("Loaded project config");
            logger.trace("Loaded project config: {}", config);
            return config;
        } catch (Exception e) {
            logger.error("Config load exception", e);
            throw new OperationIncompleteException("Config load error: " + e.getMessage(), e);
        }
    }
}